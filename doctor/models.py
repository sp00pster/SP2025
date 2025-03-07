from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class Doctor(models.Model):
    # Additional fields if we need them 

    def __str__(self):
        return f"{self.user.username}"
    
class Notification(models.Model):
    message = models.TextField()
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='notifications')
    time_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.doctor}"