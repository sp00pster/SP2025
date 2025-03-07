from django.db import models
from django.contrib.auth.models import User

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    # Additional fields if we need them 

    def __str__(self):
        return f"{self.user.username}"

class Notification(models.Model):
    message = models.TextField()
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='notifications')
    time_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.doctor}"

# I'm not sure if we actually need this one but made it just in case
class Patient(models.Model):
    age = models.IntegerField()
    test_link = models.CharField(max_length=255, unique=True)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='patients')

    def __str__(self):
        return f"Patient {self.id} (Age: {self.age})"

# Test has initial test settings 
class Test(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    start_time = models.DateTimeField(auto_now_add=True)
    end_time = models.DateTimeField(null=True, blank=True)
    language = models.CharField(max_length=50, default='English')
    # I'm not sure how we will implement sounds, for now I just made it the same as text font
    voice = models.CharField(max_length=50, default='Default Voice')
    font_size = models.IntegerField(default=14)
    font_type = models.CharField(max_length=50, default='Comic Sans') # because it's my favorite - we can change it later

    def __str__(self):
        return f"Test {self.id} for {self.patient}"

class Stimulus(models.Model):
    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='stimuli')
    sequence = models.CharField(max_length=255)
    is_practice = models.BooleanField(default=False)
    order = models.IntegerField()

    def __str__(self):
        return f"Stimulus {self.order} for {self.test}"

class Response(models.Model):
    stimulus = models.ForeignKey(Stimulus, on_delete=models.CASCADE, related_name='responses')
    patient_input = models.CharField(max_length=255)
    latency = models.FloatField()  # in seconds

    def __str__(self):
        return f"Response to {self.stimulus}"

class Result(models.Model):
    test = models.OneToOneField(Test, on_delete=models.CASCADE, related_name='result')
    accuracy = models.FloatField()
    avg_latency = models.FloatField()

    def __str__(self):
        return f"Result for {self.test}"

# Test settings
class Configuration(models.Model):
    patient = models.OneToOneField(Patient, on_delete=models.CASCADE, related_name='configuration')
    language = models.CharField(max_length=50, default='English')
    # I'm not sure how we will implement sounds, for now I just made it the same as text font
    voice = models.CharField(max_length=50, default='Default Voice')
    font_size = models.IntegerField(default=14)
    font_type = models.CharField(max_length=50, default='Comic Sans') # because it's my favorite - we can change

    def __str__(self):
        return f"Configuration for {self.patient}"
