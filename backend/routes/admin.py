from django.contrib import admin

from .models import FareReport, FareVerification, Route, TipTransaction
admin.site.register([Route, FareReport, FareVerification, TipTransaction])
