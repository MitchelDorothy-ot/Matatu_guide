from django.contrib import admin

from .models import FareReport, FareVerification, Route, TipTransaction

admin.site.site_header = 'Nauli administration'
admin.site.site_title = 'Nauli admin'
admin.site.index_title = 'Manage routes, fare reports and tips'


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ('origin', 'destination', 'sacco_name', 'boarding_point', 'route_number')
    search_fields = ('origin', 'destination', 'sacco_name')
    list_filter = ('sacco_name',)


@admin.register(FareReport)
class FareReportAdmin(admin.ModelAdmin):
    list_display = ('route', 'amount_paid', 'time_of_day', 'contributor_name',
                    'verification_count', 'dispute_count', 'is_flagged', 'created_at')
    list_filter = ('time_of_day', 'is_flagged', 'route')
    search_fields = ('contributor_name', 'route__origin', 'route__destination')
    list_editable = ('is_flagged',)
    date_hierarchy = 'created_at'
    actions = ['flag_selected', 'unflag_selected']

    @admin.action(description='Hide selected reports from typical fares (flag)')
    def flag_selected(self, request, queryset):
        queryset.update(is_flagged=True)

    @admin.action(description='Restore selected reports (unflag)')
    def unflag_selected(self, request, queryset):
        queryset.update(is_flagged=False)


@admin.register(FareVerification)
class FareVerificationAdmin(admin.ModelAdmin):
    list_display = ('report', 'agrees')
    list_filter = ('agrees',)


@admin.register(TipTransaction)
class TipTransactionAdmin(admin.ModelAdmin):
    list_display = ('fare_report', 'amount', 'status', 'mpesa_receipt_number', 'created_at')
    list_filter = ('status',)
    readonly_fields = ('checkout_request_id', 'mpesa_receipt_number')