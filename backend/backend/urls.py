from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path


def home(request):
    return HttpResponse(
        '<h1>Nauli API</h1><p>Backend for the Nauli matatu fare guide.</p>'
        '<ul><li><a href="/api/routes/">Routes API</a></li><li><a href="/admin/">Admin</a></li></ul>')


urlpatterns = [
    path('', home),
    path('admin/', admin.site.urls),
    path('api/', include('routes.urls')),
]