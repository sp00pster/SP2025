from django.db import models
from doctor.models import Doctor

# Create your models here.

class Test(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient_age = models.IntegerField()
    created_time = models.DateTimeField(auto_now_add=True)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    language = models.CharField(max_length=50, default='English')

    def __str__(self):
        return f"Test {self.id} for {self.doctor}"
    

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
    accuracy = models.FloatField() #percentage: decimal between 0 and 1
    avg_latency = models.FloatField()
    
    def __str__(self):
        return f"Result for {self.test}"
    
#Configuration is created when Doctor creates the Test, with the Test's language
class Configuration(models.Model):
    test = models.OneToOneField(Test, on_delete=models.CASCADE, related_name='configuration')
    language = models.CharField(max_length=50, default='English')
    voice = models.CharField(max_length=50, default='Default Voice')
    font_size = models.IntegerField(default=14)
    font_type = models.CharField(max_length=50, default='Comic Sans') # because it's my favorite - we can change

    def __str__(self):
        return f"Configuration for {self.test}"
