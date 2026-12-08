from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response

from .models import FareReport, FareVerification, Route
from .serializers import FareReportSerializer, RouteDetailSerializer, RouteSerializer, valid_phone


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