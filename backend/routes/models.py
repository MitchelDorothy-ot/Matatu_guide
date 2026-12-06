from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Route(models.Model): 
    origin = models.CharField(max_length=100) #like Rongai
    destination = models.CharField(max_length=100)
    sacco_name = models.CharField(max_length=100) #super metro
    boarding_point = models.CharField(max_length=100) #like Rongai stage
    official_off_peak_fare = models.CharField(max_length=100)
    official_peak_fare = models.CharField(max_length=100)
    route_number = models.CharField(max_length=10)
    # route_description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.origin} to {self.destination} - {self.sacco_name}"

class FareReport(models.Model):
    TIME_CHOICES = [
        ('peak', 'Peak'),
        ('off_peak', 'Off-Peak'),
    ]
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='fare_reports')
    contributor_name = models.CharField(max_length=100, default="Anonymous Commuter")
    contributer_phone = models.CharField(max_length=15, help_text="Format: +2547XXXXXXXX")
    amount_paid = models.PositiveBigIntegerField(help_text="Amount paid in KES")
    time_of_day = models.TimeField(max_length=10, choices=TIME_CHOICES, default='Off-Peak')
    notes = models.CharField(max_length=255, blank=True, null=True, help_text="Optional notes about the fare report")
    verification_count = models.PositiveIntegerField(default=0, help_text="Number of times this fare report has been verified by other users")
    is_flagged = models.BooleanField(default=False, help_text="Indicates if the fare report has been flagged for review")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Fare Report for {self.route} - kes{self.amount_paid} ({self.time_of_day}) by {self.contributor_name}"

class TipTransaction(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]
    fare_report = models.ForeignKey(FareReport, on_delete=models.CASCADE, related_name='tips')
    sender_phone = models.CharField(max_length=15)
    amount = models.PositiveIntegerField()
    checkout_request_id = models.CharField(max_length=100, unique=True)
    mpesa_receipt_number = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Tip KES {self.amount} - {self.status} ({self.checkout_request_id})"