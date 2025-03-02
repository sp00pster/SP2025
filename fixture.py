import os
import django
import random
from django.contrib.auth.models import User
from basic.models import Doctor, Patient, Notification, Test

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

def create_dummy_data():
    # Create Users and Doctors
    for i in range(5):
        user = User.objects.create_user(username=f'doctor{i}', password='password123')
        doctor = Doctor.objects.create(user=user)
        print(f'Created Doctor: {doctor}')
        
        # Create Patients
        for j in range(3):
            patient = Patient.objects.create(
                age=random.randint(20, 80),
                test_link=f'test_link_{i}_{j}',
                doctor=doctor
            )
            print(f'Created Patient: {patient}')
            
          

if __name__ == "__main__":
    create_dummy_data()
