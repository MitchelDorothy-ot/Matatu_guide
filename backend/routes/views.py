from django.views.decorators.csrf import csrf_exempt
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Route, FareReport, TipTransaction
from .serializers import RouteSerializer, FareReportSerializer

@api_view(['GET'])
def route_list(request):
    origin = request.GET.get('origin', '').strip()
    destination = request.GET.get('destination', '').strip()

    routes = Route.objects.all().order_by('origin')
    if origin:
        routes = routes.filter(origin__icontains=origin)
    if destination:
        routes = routes.filter(destination__icontains=destination)

    serializer = RouteSerializer(routes, many=True)
    return Response(serializer.data)
