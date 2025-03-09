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
doctors = [Doctor.objects.create_user(
    username= "doc" + str(i)) for i in range(0,10)]

for d in doctors:
    d.save()
    print(f'Created Doctor: {d}')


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
    
### Response and Stimulus:
### Julie will add fake data when the models are finished