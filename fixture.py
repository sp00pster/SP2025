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
    

#Stimulus - THESE ARE SAMPLES, NOT FINAL
stimuli = []
stimuli.append(Stimulus.objects.create(id=1,numbers_only=True,span=5,is_practice=True,
                             sequence=[5,6,4,3,2], ordered_sequence=[2,3,4,5,6]))
stimuli.append(Stimulus.objects.create(id=2,numbers_only=False,span=5,is_practice=True,
                             sequence=['T','H',9,3,'A'], ordered_sequence=[3,9,'A','H','T']))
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