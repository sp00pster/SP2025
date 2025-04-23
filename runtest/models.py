from django.db import models
from doctor.models import Doctor

class Test(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    test_completed = models.BooleanField(default=False)
    patient_age = models.IntegerField()
    created_time = models.DateTimeField(auto_now_add=True)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    completed = models.BooleanField(default=False)
    language = models.CharField(max_length=50, default='English')
    font_size = models.CharField(max_length=20, default='medium', 
                               choices=[('small', 'Small'), ('medium', 'Medium'), ('large', 'Large')])
    font_type = models.CharField(max_length=50, default='Arial',
                               choices=[('times', 'Times New Roman'), ('arial', 'Arial'), ('roboto', 'Roboto')])
    voice = models.CharField(max_length=50, default='voice1',
                        choices=[('voice1', 'Voice 1'), ('voice2', 'Voice 2')])
    auto_voice = models.BooleanField(default=True)

    def __str__(self):
        return f"Test {self.id} for {self.doctor}"

class Stimulus(models.Model):
    test = models.ForeignKey('Test', on_delete=models.CASCADE, null=True)  # Null for fixture stimuli
    numbers_only = models.BooleanField()
    is_practice = models.BooleanField()
    sequence = models.CharField(max_length=50)
    ordered_sequence = models.CharField(max_length=50)
    span = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ['is_practice', 'numbers_only', 'id']

    def __str__(self):
        return f"Stimulus {self.id}: {self.sequence} (Correct: {self.ordered_sequence})"

class Response(models.Model):
    stimulus = models.ForeignKey(Stimulus, on_delete=models.CASCADE, related_name='responses')
    test = models.ForeignKey(Test, on_delete=models.CASCADE)
    response = models.JSONField()  
    latencies = models.JSONField()
    accuracy = models.FloatField()
    avg_latency = models.FloatField()
    is_correct = models.FloatField(default=0.0)

    def __str__(self):
        return f"Response to {self.stimulus}: {self.response} (Correct: {self.is_correct})"

    def save(self, *args, **kwargs):
        response_chars = self.response
        ordered_chars = self.stimulus.ordered_sequence.split(',')
        matching_chars = sum(1 for r, o in zip(response_chars, ordered_chars) if r == o)
        total_chars = len(ordered_chars)
        self.is_correct = matching_chars / total_chars if total_chars > 0 else 0.0
        super().save(*args, **kwargs)

class Result(models.Model):
    test = models.OneToOneField(Test, on_delete=models.CASCADE, related_name='result')
    accuracy = models.FloatField()
    avg_latency = models.FloatField()
    
    def __str__(self):
        return f"Result for {self.test}"