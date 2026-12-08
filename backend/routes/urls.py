from django.urls import path

from . import views

urlpatterns = [
    path('routes/', views.route_list),
    path('routes/<int:pk>/', views.route_detail),
    path('routes/<int:pk>/reports/', views.add_report),
    path('reports/<int:pk>/verify/', views.verify_report),
]