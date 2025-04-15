from django.db import models
from django.forms import ValidationError
from doctor.models import Doctor
import random
import json

class Test(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)

    practice_completed = models.BooleanField(default=False)
    test_completed = models.BooleanField(default=False)

    patient_age = models.IntegerField()
    created_time = models.DateTimeField(auto_now_add=True)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    language = models.CharField(max_length=50, default='English')
    # Moved from Configuration
    font_size = models.CharField(max_length=20, default='medium', 
                               choices=[('small', 'Small'), 
                                       ('medium', 'Medium'), 
                                       ('large', 'Large')])
    font_type = models.CharField(max_length=50, default='Arial',
                               choices=[('times', 'Times New Roman'),
                                       ('arial', 'Arial'),
                                       ('roboto', 'Roboto')])
    voice = models.CharField(max_length=50, default='voice1',
                        choices=[('voice1', 'Voice 1'), ('voice2', 'Voice 2')])

    def __str__(self):
        return f"Test {self.id} for {self.doctor}"

class StimulusManager(models.Manager):
    def create_practice_set(self, test):
        """Create 2 digit-only and 2 mixed practice stimuli"""
        stimuli = []
        
        # Create 2 digit-only practice stimuli
        for _ in range(2):
            stimuli.append(Stimulus.create_random(
                test=test,
                is_practice=True,
                numbers_only=True,
                span=4
            ))
        
        # Create 2 mixed practice stimuli
        for _ in range(2):
            stimuli.append(Stimulus.create_random(
                test=test,
                is_practice=True,
                numbers_only=False,
                span=4
            ))
        
        return stimuli

    def create_test_set(self, test):
        """Create 6 digit-only and 6 mixed test stimuli"""
        stimuli = []
        
        # Create 6 digit-only test stimuli
        for span in [4, 4, 4, 5, 5, 5]:
            stimuli.append(Stimulus.create_random(
                test=test,
                is_practice=False,
                numbers_only=True,
                span=span
            ))
        
        # Create 6 mixed test stimuli
        for span in [4, 4, 4, 5, 5, 5]:
            stimuli.append(Stimulus.create_random(
                test=test,
                is_practice=False,
                numbers_only=False,
                span=span
            ))
        
        return stimuli

class Stimulus(models.Model):
    DIGITS = ['1', '2', '3', '4', '6', '7', '8', '9']
    LETTERS = ['B', 'F', 'K', 'M', 'R', 'U', 'X', 'Y']
    
    test = models.ForeignKey('Test', on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    numbers_only = models.BooleanField()
    is_practice = models.BooleanField()
    sequence = models.CharField(max_length=50)
    ordered_sequence = models.CharField(max_length=50)
    span_length = models.PositiveSmallIntegerField(default=4)

    class Meta:
        ordering = ['is_practice', 'numbers_only', 'id']

    @classmethod
    def create_random(cls, test, is_practice, numbers_only, span=None):
        span = span or random.choice([4, 5])
        
        if numbers_only:
            sequence = random.sample(cls.DIGITS, span)
            ordered = sorted(sequence)
        else:
            num_digits = max(2, span - 2)
            num_letters = span - num_digits
            digits = random.sample(cls.DIGITS, num_digits)
            letters = random.sample(cls.LETTERS, num_letters)
            sequence = digits + letters
            random.shuffle(sequence)
            ordered = sorted(digits) + sorted(letters)
        
        return cls.objects.create(
            test=test,
            is_practice=is_practice,
            numbers_only=numbers_only,
            sequence=''.join(sequence),
            ordered_sequence=''.join(ordered),
            span_length=span
        )  

class Response(models.Model):
    stimulus = models.ForeignKey(Stimulus, on_delete=models.CASCADE, related_name='responses')
    test = models.ForeignKey(Test, on_delete=models.CASCADE)
    response = models.CharField(max_length=50)
    latencies = models.JSONField()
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