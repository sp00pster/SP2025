from django.db import models
from django.forms import ValidationError
from doctor.models import Doctor
import random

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

class StimulusManager(models.Manager):
    def create_practice_set(self, test):
        """Create 2 digit-only and 2 mixed practice stimuli"""
        stimuli = []
        
        # Create 2 digit-only practice stimuli
        for _ in range(2):
            sequence = random.sample(ALLOWED_DIGITS, k=4)  # 4-span
            stimuli.append(self.create(
                test=test,
                numbers_only=True,
                is_practice=True,
                sequence=sequence,
                ordered_sequence=sorted(sequence)
            ))
        
        # Create 2 mixed practice stimuli
        for _ in range(2):
            digits = random.sample(ALLOWED_DIGITS, k=2)
            letters = random.sample(ALLOWED_LETTERS, k=2)
            sequence = digits + letters
            random.shuffle(sequence)
            stimuli.append(self.create(
                test=test,
                numbers_only=False,
                is_practice=True,
                sequence=sequence,
                ordered_sequence=sorted(digits) + sorted(letters)
            ))
        
        return stimuli

    def create_test_set(self, test):
        """Create 6 digit-only and 6 mixed test stimuli"""
        stimuli = []
        
        # Create 6 digit-only test stimuli (mix of 4-span and 5-span)
        for span in [4, 4, 4, 5, 5, 5]:  # 3 of each span
            sequence = random.sample(ALLOWED_DIGITS, k=span)
            stimuli.append(self.create(
                test=test,
                numbers_only=True,
                is_practice=False,
                sequence=sequence,
                ordered_sequence=sorted(sequence)
            ))
        
        # Create 6 mixed test stimuli (mix of 4-span and 5-span)
        for span in [4, 4, 4, 5, 5, 5]:  # 3 of each span
            num_digits = max(2, span - 2)  # At least 2 digits
            num_letters = span - num_digits
            digits = random.sample(ALLOWED_DIGITS, k=num_digits)
            letters = random.sample(ALLOWED_LETTERS, k=num_letters)
            sequence = digits + letters
            random.shuffle(sequence)
            stimuli.append(self.create(
                test=test,
                numbers_only=False,
                is_practice=False,
                sequence=sequence,
                ordered_sequence=sorted(digits) + sorted(letters)
            ))
        
        return stimuli


class Stimulus(models.Model):
    DIGITS = ['1', '2', '3', '4', '6', '7', '8', '9']
    LETTERS = ['B', 'F', 'K', 'M', 'R', 'U', 'X', 'Y']
    
    test = models.ForeignKey('Test', on_delete=models.CASCADE, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    numbers_only = models.BooleanField()
    is_practice = models.BooleanField()
    sequence = models.JSONField()
    ordered_sequence = models.JSONField()

    class Meta:
        ordering = ['is_practice', 'numbers_only', 'id']

    def __str__(self):
        type_str = 'Practice' if self.is_practice else 'Test'
        content_str = 'Digits' if self.numbers_only else 'Mixed'
        return f"{type_str} {content_str} Stimulus"

    @classmethod
    def create_random(cls, test, is_practice, numbers_only, span=None):
        span = span or random.choice([4, 5])
        sequence = []  # Initialize sequence
        
        if numbers_only:
            sequence = random.sample(cls.DIGITS, span)
            ordered = sorted(sequence)
        else:
            num_digits = max(2, random.randint(2, span-2))  # Fix syntax error here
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
            sequence=''.join(sequence),  # Now always defined
            ordered_sequence=''.join(ordered)
        )

    def clean(self):
        """Validate stimulus data"""
        # Convert string to list for validation
        sequence_chars = list(self.sequence)
        ordered_chars = list(self.ordered_sequence)
        
        allowed = set(self.DIGITS + ([] if self.numbers_only else self.LETTERS))
        if any(char not in allowed for char in sequence_chars):
            raise ValidationError("Invalid characters for stimulus type")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def span(self):
        return len(self.sequence)
    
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