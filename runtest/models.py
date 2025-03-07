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
    
###

class Stimulus(models.Model):
    #There will be exactly 16 stimuli. (two practice for each phase)
    #A Stimulus is **NOT** tied to an individual test.
    id = models.IntegerField(primary_key=True)
    numbers_only = models.BooleanField()
    span = models.IntegerField() #length; 4 or 5
    is_practice = models.BooleanField(default=False)
    sequence = models.JSONField(encoder=None,decoder=None) #ordered list
    ordered_sequence = models.JSONField(encoder=None,decoder=None) #ordered list

    def __str__(self):
        return f"Stimulus {self.id}: {self.sequence} -> {self.ordered_sequence}"

#The Response object is created in the View that runs the test, and saved to the database
#at the end of the stimulus.
class Response(models.Model):
    stimulus = models.ForeignKey(Stimulus, on_delete=models.CASCADE, related_name='responses')
    test = models.ForeignKey(Test, on_delete=models.CASCADE)
    response = models.JSONField(encoder=None,decoder=None) #ordered list
    latencies = models.JSONField(encoder=None,decoder=None) #ordered list
    accuracy = models.FloatField() #percentage: decimal between 0 and 1
    avg_latency = models.FloatField()

    def __str__(self):
        return f"Response to {self.stimulus}: {self.response}"

###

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
