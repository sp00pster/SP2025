from django.db import models
from doctor.models import Doctor

class Test(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient_age = models.IntegerField()
    created_time = models.DateTimeField(auto_now_add=True)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    completed = models.BooleanField(default=False)
    language = models.CharField(max_length=50, default='English')
    # Moved from Configuration
    voice = models.CharField(max_length=50, default='Default Voice')
    font_size = models.CharField(max_length=20, default='medium', 
                               choices=[('small', 'Small'), 
                                       ('medium', 'Medium'), 
                                       ('large', 'Large')])
    font_type = models.CharField(max_length=50, default='Arial',
                               choices=[('times', 'Times New Roman'),
                                       ('arial', 'Arial'),
                                       ('roboto', 'Roboto')])

    def __str__(self):
        return f"Test {self.id} for {self.doctor}"

# Stimulus and Response models remain the same as before
class Stimulus(models.Model):
    id = models.IntegerField(primary_key=True)
    numbers_only = models.BooleanField()
    span = models.IntegerField() #length; 4 or 5
    is_practice = models.BooleanField(default=False)
    sequence = models.JSONField(encoder=None,decoder=None)
    ordered_sequence = models.JSONField(encoder=None,decoder=None)

    def __str__(self):
        return f"Stimulus {self.id}: {self.sequence} -> {self.ordered_sequence}"

class Response(models.Model):
    stimulus = models.ForeignKey(Stimulus, on_delete=models.CASCADE, related_name='responses')
    test = models.ForeignKey(Test, on_delete=models.CASCADE)
    response = models.JSONField(encoder=None,decoder=None)
    latencies = models.JSONField(encoder=None,decoder=None)
    accuracy = models.FloatField()
    avg_latency = models.FloatField()

    def __str__(self):
        return f"Response to {self.stimulus}: {self.response}"

class Result(models.Model):
    test = models.OneToOneField(Test, on_delete=models.CASCADE, related_name='result')
    accuracy = models.FloatField()
    avg_latency = models.FloatField()
    
    def __str__(self):
        return f"Result for {self.test}"