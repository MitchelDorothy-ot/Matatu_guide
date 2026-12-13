from unittest import mock
from django.test import TestCase

from .models import Route, TipTransaction


class GuideTests(TestCase):
    def setUp(self):
        self.route = Route.objects.create(origin='Rongai', destination='Nairobi CBD')
        self.report = lambda amt=100, phone='0711111111', period='peak': self.client.post(
            f'/api/routes/{self.route.id}/reports/',
            {'contributor_phone': phone, 'amount_paid': amt, 'time_of_day': period},
            content_type='application/json')

    def test_report_search_and_phone_is_hidden(self):
        r = self.report()
        print(r.json())
        self.assertEqual(r.status_code, 201)
        found = self.client.get('/api/routes/?origin=ron&destination=cbd').json()
        self.assertEqual(found[0]['typical_peak_fare'], 100)
        self.assertNotIn('contributor_phone', r.json()['fare_reports'][0])

    def test_bad_input_rejected(self):
        self.assertEqual(self.report(amt=5).status_code, 400)
        self.assertEqual(self.report(phone='123').status_code, 400)

    def test_disputed_report_leaves_typical_fare_and_votes_are_limited(self):
        rid = self.report(amt=500).json()['fare_reports'][0]['id']
        vote = lambda phone, agrees: self.client.post(f'/api/reports/{rid}/verify/',
                                                      {'phone': phone, 'agrees': agrees}, content_type='application/json')
        self.assertEqual(vote('0711111111', True).status_code, 400)   # own report
        vote('0722222222', False)
        vote('0722222222', False)                                     # same phone twice still counts once
        self.assertIsNotNone(self.client.get('/api/routes/').json()[0]['typical_peak_fare'])
        vote('0733333333', False)
        self.assertIsNone(self.client.get('/api/routes/').json()[0]['typical_peak_fare'])


    def test_tip_and_callback(self):
        rid = self.report().json()['fare_reports'][0]['id']
        with mock.patch('routes.mpesa.stk_push', return_value={'CheckoutRequestID': 'ws_CO_1'}):
            r = self.client.post(f'/api/reports/{rid}/tip/', {'sender_phone': '0744444444', 'amount': 20},
                                 content_type='application/json')
        self.assertEqual(r.status_code, 201)
        cb = {'Body': {'stkCallback': {'CheckoutRequestID': 'ws_CO_1', 'ResultCode': 0,
              'CallbackMetadata': {'Item': [{'Name': 'MpesaReceiptNumber', 'Value': 'ABC123'}]}}}}
        self.client.post('/api/mpesa/callback/', cb, content_type='application/json')
        tip = TipTransaction.objects.get()
        self.assertEqual((tip.status, tip.mpesa_receipt_number), ('SUCCESS', 'ABC123'))