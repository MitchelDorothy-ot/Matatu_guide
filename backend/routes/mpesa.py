import base64
from datetime import datetime

import requests
from django.conf import settings


def _base():
    return 'https://api.safaricom.co.ke' if settings.MPESA_ENV == 'production' else 'https://sandbox.safaricom.co.ke'


def _token():
    r = requests.get(_base() + '/oauth/v1/generate?grant_type=client_credentials',
                     auth=(settings.MPESA_CONSUMER_KEY, settings.MPESA_CONSUMER_SECRET), timeout=20)
    r.raise_for_status()
    return r.json()['access_token']


def stk_push(phone, amount, reference):
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    password = base64.b64encode(f'{settings.MPESA_SHORTCODE}{settings.MPESA_PASSKEY}{timestamp}'.encode()).decode()
    body = {
        'BusinessShortCode': settings.MPESA_SHORTCODE, 'Password': password, 'Timestamp': timestamp,
        'TransactionType': 'CustomerPayBillOnline', 'Amount': amount,
        'PartyA': phone, 'PartyB': settings.MPESA_SHORTCODE, 'PhoneNumber': phone,
        'CallBackURL': settings.MPESA_CALLBACK_URL,
        'AccountReference': reference, 'TransactionDesc': 'Matatu guide tip',
    }
    r = requests.post(_base() + '/mpesa/stkpush/v1/processrequest', json=body,
                      headers={'Authorization': 'Bearer ' + _token()}, timeout=20)
    r.raise_for_status()
    return r.json()