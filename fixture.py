from doctor.models import Doctor, Notification
from runtest.models import Test, Configuration, Stimulus, Response, Result
from django.utils import timezone
from django.contrib.auth.models import User
import random

### Delete existing objects
for c in [Doctor, Notification, Test, Configuration, Stimulus, Response, Result]:
    c.objects.all().delete()

### Dummy data

#Doctors
doctors = []
for i in range(0, 10):
    doctor = Doctor.objects.create_user(
        username=f"doc{i}",
        password=f"password{i}"  # Each doctor gets a unique password
    )
    doctor.save()
    doctors.append(doctor)
    print(f'Created Doctor: {doctor} with password: password{i}')

#Tests
tests = []
for d in doctors[0:9]:
    tests.append(Test.objects.create(
        doctor=d,patient_age=random.randint(18,120),language='English'))
tests.append(Test.objects.create(
    doctor=doctors[0],patient_age=random.randint(18,120),language='German'))
for t in tests[0:7]:
    t.start_time = timezone.now()
    t.end_time = timezone.now()

for t in tests:
    t.save()
    print(f'Created: {t}')

#Configurations
configurations = []
for t in tests:
    if (t.id % 2 == 0):
        configurations.append(
            Configuration.objects.create(test=t))
    else:
        configurations.append(
            Configuration.objects.create(test=t,
            voice='Voice 1',font_size=16,font_type='OpenDyslexic3'))

for c in configurations:
    c.save()
    print(f'Created: {c}')

#Results
results = []
for t in tests[0:7]:
    accuracy = random.uniform(0,1)
    avg_latency = random.uniform(0.8,5.0)
    results.append(Result.objects.create(
        test=t,accuracy=accuracy, avg_latency=avg_latency))

for r in results:
    r.save
    print(f'Created: {r}')

#Notifications
notifications = []
for t in tests[0:7]:
    notifications.append(Notification.objects.create(
        message=f'Test {t.id} finished.',doctor=t.doctor))
t = tests[8]
notifications.append(Notification.objects.create(
    message=f'Patient had a problem with Test {t.id}',doctor=t.doctor))
#this notification might end up worded differently or not existing at all

for n in notifications:
    n.save()
    print(f'Created Notification for Doctor {n.doctor}: ' + 
          f'{n.message}')
    

#Stimulus
#These are the stimuli we will use - not samples anymore
#Each stimulus has attributes to label it: numbers_only, span, and is_practice
#They can be retrieved by id; they are in this order:
#   [0-1] digit practice
#   [2-7] digit test
#   [8-9] mixed practice
#   [10-15] mixed test
stimuli = []
stimuli.append(Stimulus.objects.create(id=0,
	numbers_only=True, span=4, is_practice=True,
	sequence='["8", "6", "7", "2"]',
	ordered_sequence='["2", "6", "7", "8"]'))
stimuli.append(Stimulus.objects.create(id=1,
	numbers_only=True, span=4, is_practice=True,
	sequence='["7", "6", "2", "1"]',
	ordered_sequence='["1", "2", "6", "7"]'))
stimuli.append(Stimulus.objects.create(id=2,
	numbers_only=True, span=4, is_practice=False,
	sequence='["6", "2", "9", "8"]',
	ordered_sequence='["2", "6", "8", "9"]'))
stimuli.append(Stimulus.objects.create(id=3,
	numbers_only=True, span=4, is_practice=False,
	sequence='["8", "7", "3", "4"]',
	ordered_sequence='["3", "4", "7", "8"]'))
stimuli.append(Stimulus.objects.create(id=4,
	numbers_only=True, span=5, is_practice=False,
	sequence='["4", "6", "2", "3", "7"]',
	ordered_sequence='["2", "3", "4", "6", "7"]'))
stimuli.append(Stimulus.objects.create(id=5,
	numbers_only=True, span=5, is_practice=False,
	sequence='["6", "8", "9", "1", "7"]',
	ordered_sequence='["1", "6", "7", "8", "9"]'))
stimuli.append(Stimulus.objects.create(id=6,
	numbers_only=True, span=5, is_practice=False,
	sequence='["6", "7", "1", "4", "8"]',
	ordered_sequence='["1", "4", "6", "7", "8"]'))
stimuli.append(Stimulus.objects.create(id=7,
	numbers_only=True, span=5, is_practice=False,
	sequence='["8", "1", "6", "2", "7"]',
	ordered_sequence='["1", "2", "6", "7", "8"]'))
stimuli.append(Stimulus.objects.create(id=8,
	numbers_only=False, span=4, is_practice=True,
	sequence='["4", "X", "6", "1"]',
	ordered_sequence='["1", "4", "6", "X"]'))
stimuli.append(Stimulus.objects.create(id=9,
	numbers_only=False, span=4, is_practice=True,
	sequence='["U", "4", "X", "9"]',
	ordered_sequence='["4", "9", "U", "X"]'))
stimuli.append(Stimulus.objects.create(id=10,
	numbers_only=False, span=4, is_practice=False,
	sequence='["2", "3", "B", "F"]',
	ordered_sequence='["2", "3", "B", "F"]'))
stimuli.append(Stimulus.objects.create(id=11,
	numbers_only=False, span=4, is_practice=False,
	sequence='["R", "2", "K", "B"]',
	ordered_sequence='["2", "B", "K", "R"]'))
stimuli.append(Stimulus.objects.create(id=12,
	numbers_only=False, span=5, is_practice=False,
	sequence='["B", "X", "M", "2", "7"]',
	ordered_sequence='["2", "7", "B", "M", "X"]'))
stimuli.append(Stimulus.objects.create(id=13,
	numbers_only=False, span=5, is_practice=False,
	sequence='["2", "M", "3", "F", "4"]',
	ordered_sequence='["2", "3", "4", "F", "M"]'))
stimuli.append(Stimulus.objects.create(id=14,
	numbers_only=False, span=5, is_practice=False,
	sequence='["Y", "K", "F", "8", "2"]',
	ordered_sequence='["2", "8", "F", "K", "Y"]'))
stimuli.append(Stimulus.objects.create(id=15,
	numbers_only=False, span=5, is_practice=False,
	sequence='["6", "F", "2", "3", "X"]',
	ordered_sequence='["2", "3", "6", "F", "X"]'))


#stimuli.append(Stimulus.objects.create(id=1,numbers_only=True,span=5,is_practice=True,
#                             sequence=[5,6,4,3,2], ordered_sequence=[2,3,4,5,6]))
#stimuli.append(Stimulus.objects.create(id=2,numbers_only=False,span=5,is_practice=True,
#                             sequence=['T','H',9,3,'A'], ordered_sequence=[3,9,'A','H','T']))

for s in stimuli:
    s.save()
    print(f'{s}')


#Response
responses = []
for t in tests[0:7]:
    for s in stimuli:
        responses.append(Response.objects.create(
            stimulus=s,test=t,
            response=s.sequence,latencies=[0,0,0,1,1],
            accuracy=1,avg_latency=.5
        ))

for response in responses:
    response.save()
    print(f'{response}')