from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from . import mpesa
from .models import FareReport, FareVerification, Route, TipTransaction
from .serializers import (FareReportSerializer, RouteDetailSerializer, RouteSerializer,
                          TipTransactionSerializer, valid_phone)
from rest_framework.exceptions import ValidationError


@api_view(['GET'])
def route_list(request):
    origin = request.GET.get('origin', '').strip()
    destination = request.GET.get('destination', '').strip()
    routes = Route.objects.all().order_by('origin')
    if origin:
        routes = routes.filter(origin__icontains=origin)
    if destination:
        routes = routes.filter(destination__icontains=destination)
    return Response(RouteSerializer(routes, many=True).data)


@api_view(['GET'])
def route_detail(request, pk):
    try:
        return Response(RouteDetailSerializer(Route.objects.get(pk=pk)).data)
    except Route.DoesNotExist:
        return Response({'error': 'Route not found.'}, status=404)


@api_view(['POST'])
def add_report(request, pk):
    try:
        route = Route.objects.get(pk=pk)
    except Route.DoesNotExist:
        return Response({'error': 'Route not found.'}, status=404)
    serializer = FareReportSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    serializer.save(route=route)
    return Response(RouteDetailSerializer(route).data, status=status.HTTP_201_CREATED)


@api_view(['POST'])
def verify_report(request, pk):
    """Confirm or dispute a report. One vote per phone number."""
    try:
        report = FareReport.objects.get(pk=pk)
        phone = valid_phone(request.data.get('phone', ''))
    except FareReport.DoesNotExist:
        return Response({'error': 'Report not found.'}, status=404)
    except ValidationError as e:
        return Response({'error': e.detail[0]}, status=400)
    if phone == report.contributor_phone:
        return Response({'error': "You can't vote on your own report."}, status=400)
    agrees = request.data.get('agrees') in (True, 'true', 'True', '1', 1)
    FareVerification.objects.update_or_create(report=report, phone=phone, defaults={'agrees': agrees})
    report.verification_count = report.verifications.filter(agrees=True).count()
    report.dispute_count = report.verifications.filter(agrees=False).count()
    report.is_flagged = report.dispute_count >= report.verification_count + 2
    report.save()
    return Response(RouteDetailSerializer(report.route).data)


@api_view(['POST'])
def tip_report(request, pk):
    """Start an M-Pesa STK Push. Note: money goes to YOUR shortcode (sandbox), not to the contributor.
    Paying a person's phone needs the B2C API, which requires Safaricom production approval."""
    try:
        report = FareReport.objects.get(pk=pk)
        phone = valid_phone(request.data.get('sender_phone', ''))
        amount = int(request.data.get('amount'))
    except FareReport.DoesNotExist:
        return Response({'error': 'Report not found.'}, status=404)
    except ValidationError as e:
        return Response({'error': e.detail[0]}, status=400)
    except (TypeError, ValueError):
        return Response({'error': 'Enter the tip as a number.'}, status=400)
    if not 1 <= amount <= 500:
        return Response({'error': 'Tips must be between 1 and 500 KES.'}, status=400)
    try:
        result = mpesa.stk_push(phone, amount, f'TIP{report.id}')
    except Exception:
        return Response({'error': 'M-Pesa could not start the payment. Check your Daraja settings.'}, status=502)
    tip = TipTransaction.objects.create(fare_report=report, sender_phone=phone, amount=amount,
                                        checkout_request_id=result['CheckoutRequestID'])
    return Response(TipTransactionSerializer(tip).data, status=201)


@api_view(['POST'])
def mpesa_callback(request):
    """Safaricom posts the payment result here."""
    cb = request.data.get('Body', {}).get('stkCallback', {})
    tip = TipTransaction.objects.filter(checkout_request_id=cb.get('CheckoutRequestID')).first()
    if tip:
        tip.status = 'SUCCESS' if cb.get('ResultCode') == 0 else 'FAILED'
        for item in cb.get('CallbackMetadata', {}).get('Item', []):
            if item.get('Name') == 'MpesaReceiptNumber':
                tip.mpesa_receipt_number = item.get('Value')
        tip.save()
    return Response({'ResultCode': 0, 'ResultDesc': 'Accepted'})


@api_view(['GET'])
def tip_status(request, pk):
    try:
        return Response(TipTransactionSerializer(TipTransaction.objects.get(pk=pk)).data)
    except TipTransaction.DoesNotExist:
        return Response({'error': 'Tip not found.'}, status=404)
