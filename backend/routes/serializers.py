from rest_framework import serializers

from .models import FareReport, Route, TipTransaction


def normalize_phone(phone):
    p = phone.strip().replace(' ', '').lstrip('+')
    if p.startswith('0'):
        p = '254' + p[1:]
    return p


def valid_phone(value):
    phone = normalize_phone(value)
    if not (phone.startswith('254') and len(phone) == 12 and phone.isdigit()):
        raise serializers.ValidationError('Enter a Safaricom number like 0712345678.')
    return phone


class FareReportSerializer(serializers.ModelSerializer):
    # write_only: the phone number is accepted but never sent back to other users
    contributor_phone = serializers.CharField(write_only=True, validators=[valid_phone])

    class Meta:
        model = FareReport
        fields = ['id', 'route', 'contributor_name', 'contributor_phone', 'amount_paid', 'time_of_day',
                  'notes', 'verification_count', 'dispute_count', 'is_flagged', 'created_at']
        read_only_fields = ['route', 'verification_count', 'dispute_count', 'is_flagged', 'created_at']

    def validate_contributor_phone(self, value):
        return valid_phone(value)

    def validate_amount_paid(self, value):
        if not 10 <= value <= 1000:
            raise serializers.ValidationError('Fare must be between 10 and 1000 KES.')
        return value


def typical(route, period):
    amounts = list(route.fare_reports.filter(is_flagged=False, time_of_day=period)
                   .values_list('amount_paid', flat=True))
    return round(sum(amounts) / len(amounts)) if amounts else None


class RouteSerializer(serializers.ModelSerializer):
    typical_peak_fare = serializers.SerializerMethodField()
    typical_off_peak_fare = serializers.SerializerMethodField()

    class Meta:
        model = Route
        fields = ['id', 'origin', 'destination', 'sacco_name', 'boarding_point', 'route_number',
                  'official_off_peak_fare', 'official_peak_fare', 'typical_peak_fare', 'typical_off_peak_fare']

    def get_typical_peak_fare(self, route):
        return typical(route, 'peak')

    def get_typical_off_peak_fare(self, route):
        return typical(route, 'off_peak')


class RouteDetailSerializer(RouteSerializer):
    fare_reports = serializers.SerializerMethodField()

    class Meta(RouteSerializer.Meta):
        fields = RouteSerializer.Meta.fields + ['fare_reports']

    def get_fare_reports(self, route):
        return FareReportSerializer(route.fare_reports.order_by('-created_at')[:20], many=True).data


class TipTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = TipTransaction
        fields = ['id', 'fare_report', 'amount', 'status', 'mpesa_receipt_number', 'created_at']