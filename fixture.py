import os
import django
import random
from django.contrib.auth.models import User
from basic.models import *

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

# Create Users and Doctors
for i in range(5):
	user = User.objects.create_user(username=f'doctor{i}', password='password123')
	doctor = Doctor.objects.create(user=user)
	print(f'Created Doctor: {doctor}')
	doctor.save()

	# Create Patients
	for j in range(4):
		patient = Patient.objects.create(
			age=random.randint(20, 80),
			test_link=f'test_link_{i}_{j}',
			doctor=doctor
		)
		print(f'Created Patient: {patient}')
		patient.save()
		
patients = Patient.objects.all()
doctors = Doctor.objects.all()

# Create Notifications
notifications = []
notifications.append(Notification.objects.create(message=f'Test created for Patient {patients[0].id}', doctor=doctors[0]))
notifications.append(Notification.objects.create(message=f'Test finished for Patient {patients[0].id}', doctor=doctors[0]))
notifications.append(Notification.objects.create(message=f'Test created for Patient {patients[1].id}', doctor=doctors[0]))
notifications.append(Notification.objects.create(message=f'Test finished for Patient {patients[1].id}', doctor=doctors[0]))
# Print Notifcation
print("Notifications:")
for notification in notifications:
	print( f"Notification ID: {notification.id}, "
	f"Message: {notification.message}, "
	f"Doctor: {notification.doctor.user.username}, "
	f"Patient ID: {notification.doctor.patients.first().id}")
	notification.save()

# Create Tests 
tests = []
tests.append(Test.objects.create(doctor=doctors[0], patient=patients[0], language='English', voice='Default Voice', font_size=14, font_type='Comic Sans'))
tests.append(Test.objects.create(doctor=doctors[0], patient=patients[1], language='English', voice='Default Voice', font_size=24, font_type='Arial'))
tests.append(Test.objects.create(doctor=doctors[1], patient=patients[2], language='English', voice='Default Voice', font_size=30, font_type='Comic Sans'))
tests.append(Test.objects.create(doctor=doctors[2], patient=patients[3], language='Spanish', voice='Default Voice', font_size=14, font_type='Times New Roman'))
# Print Tests 
print("Tests:")
for test in tests:
	print( f"Test ID: {test.id}, "
		f"Doctor: {test.doctor.user.username}, "
		f"Patient: {test.patient.id}, "
		f"Language: {test.language}, "
		f"Voice: {test.voice}, "
		f"Font Size: {test.font_size}, "
		f"Font Type: {test.font_type}")
	test.save()
	
# Create Results
results = []
for test in tests:
	accuracy = random.uniform(75.0, 100.0)  
	avg_latency = random.uniform(0.8, 2.0)  
	result = Result.objects.create(test=test, accuracy=accuracy, avg_latency=avg_latency)
	results.append(result)
# Print Results
print("Results:")
for result in results:
	print( f"Result ID: {result.id}, "
	f"Test ID: {result.test.id}, "
	f"Accuracy: {result.accuracy:.2f}%, "
	f"Average Latency: {result.avg_latency:.2f}s")
	result.save()
        
    # Create Stimulus
stimulus_sequences = ['ER37', 'AB12', 'CD34', 'EF56', 'GH78']
stimuli = [
    Stimulus.objects.create(
        test=test,
        sequence=sequence,
        is_practice=(i == 1),  
        order=i
    )
    for i, sequence in enumerate(stimulus_sequences, start=1) 
]
#Print Stimulus
for stimulus in stimuli:
    print(f'Created Stimulus: {stimulus}')

    # Create reponses
responses = [Response.objects.create(
        stimulus=stimulus,
        patient_input=f'Input {i}',
        latency=1.0 + (i * 0.2)  # Latency: 1.2, 1.4, 1.6, etc.
    )
    for i, stimulus in enumerate(stimuli, start=1)
]
for response in responses:
    print(f'Created Response: {response}')

    # Create Configuration
configuration = Configuration.objects.create(
            patient=patient,
            language='English',
            voice='Default Voice',
            font_size=14,
            font_type='Comic Sans'
        )
print(f'Created Configuration: {configuration}')

    