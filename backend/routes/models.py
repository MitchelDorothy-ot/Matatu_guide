from django.db import models


class Route(models.Model):
    origin = models.CharField(max_length=100)                          # like Rongai
    destination = models.CharField(max_length=100)
    sacco_name = models.CharField(max_length=100, blank=True)          # like Super Metro
    boarding_point = models.CharField(max_length=100, blank=True)      # like Rongai stage
    route_number = models.CharField(max_length=10, blank=True)
    official_off_peak_fare = models.PositiveIntegerField(null=True, blank=True)   # KES
    official_peak_fare = models.PositiveIntegerField(null=True, blank=True)       # KES
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.origin} to {self.destination} - {self.sacco_name or 'no sacco'}"


class FareReport(models.Model):
    TIME_CHOICES = [('peak', 'Peak'), ('off_peak', 'Off-Peak')]
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='fare_reports')
    contributor_name = models.CharField(max_length=100, default='Anonymous Commuter')
    contributor_phone = models.CharField(max_length=15, help_text='Format: 2547XXXXXXXX')
    amount_paid = models.PositiveIntegerField(help_text='Amount paid in KES')
    time_of_day = models.CharField(max_length=10, choices=TIME_CHOICES, default='off_peak')
    notes = models.CharField(max_length=255, blank=True, null=True)
    verification_count = models.PositiveIntegerField(default=0, help_text='People who confirmed this fare')
    dispute_count = models.PositiveIntegerField(default=0, help_text='People who disputed this fare')
    is_flagged = models.BooleanField(default=False, help_text='Hidden from the typical fare when disputed')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.route} - KES {self.amount_paid} ({self.time_of_day}) by {self.contributor_name}'


class FareVerification(models.Model):
    """One vote per phone number per report, so nobody can confirm the same report twice."""
    report = models.ForeignKey(FareReport, on_delete=models.CASCADE, related_name='verifications')
    phone = models.CharField(max_length=15)
    agrees = models.BooleanField()

    class Meta:
        unique_together = ('report', 'phone')


class TipTransaction(models.Model):
    STATUS_CHOICES = [('PENDING', 'Pending'), ('SUCCESS', 'Success'), ('FAILED', 'Failed')]
    fare_report = models.ForeignKey(FareReport, on_delete=models.CASCADE, related_name='tips')
    sender_phone = models.CharField(max_length=15)
    amount = models.PositiveIntegerField()
    checkout_request_id = models.CharField(max_length=100, unique=True)
    mpesa_receipt_number = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Tip KES {self.amount} - {self.status} ({self.checkout_request_id})'
