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
    route = models.ForeignKey(Route, on_delete=models.CASCADE)
    reported_fare = models.CharField(max_length=100)
    report_time = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Fare Report for {self.route} at {self.report_time}"    
