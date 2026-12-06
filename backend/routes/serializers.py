from rest_framework import serializers
from .models import Route, FareReport, TipTransaction


class FareReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = FareReport
        fields = [
            'id',
            'route',
            'contributor_name',
            'contributer_phone',
            'amount_paid',
            'time_of_day',
            'notes',
            'verification_count',
            'is_flagged',
            'created_at'
        ]
        read_only_fields = ['verification_count', 'created_at']

class RouteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Route
        fields = [
            'id',
            'origin',
            'destination',
            'sacco_name',
            'boarding_stage',
            'official_off_peak_fare',
            'official_peak_fare',
            'fare_reports'
        ]

class TipTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipTransaction
        fields = '__all__'