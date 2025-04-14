from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.urls import reverse
from doctor.models import Doctor, Notification
from runtest.models import Test, Result
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required

def index(request):
    return HttpResponse("Hello, world. You're at the basic index.")

def doctor(request):
    return render(request, "doctor/doctor.html")

def test(request):
    return render(request, "doctor/test.html")

@csrf_exempt
def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            try:
                doctor = Doctor.objects.get(username=username)
                auth_login(request, user)
                return redirect('doctor:homepage')
            except Doctor.DoesNotExist:
                messages.error(request, 'Username and password do not match')
                return render(request, 'doctor/doctor.html', {
                    'username': username,
                    'password': password
                })
        else:
            messages.error(request, 'Username and password do not match')
            return render(request, 'doctor/doctor.html', {
                'username': username,
                'password': password
            })
    
    return redirect('doctor:doctor')

def logout(request):
    auth_logout(request)
    return redirect('doctor:doctor')

@login_required(login_url='doctor:doctor')
@csrf_exempt
def homepage(request):
    try:
        doctor = Doctor.objects.get(username=request.user.username)
        notifications = Notification.objects.filter(doctor=doctor).order_by('-time_created')
        
        # Get tests and results
        tests = Test.objects.filter(doctor=doctor).order_by('-created_time')
        completed_tests = tests.filter(end_time__isnull=False)
        pending_tests = tests.filter(end_time__isnull=True)
        
        # Get test results
        results = Result.objects.filter(test__doctor=doctor).order_by('-test__end_time')
        
    except Doctor.DoesNotExist:
        notifications = []
        completed_tests = []
        pending_tests = []
        results = []
    
    return render(request, "doctor/homepage.html", {
        'username': request.user.username,
        'notifications': notifications,
        'completed_tests': completed_tests,
        'pending_tests': pending_tests,
        'results': results
    })

@login_required(login_url='doctor:doctor')
def test_history(request):
    try:
        doctor = Doctor.objects.get(username=request.user.username)
        tests = Test.objects.filter(doctor=doctor).order_by('-created_time')
    except Doctor.DoesNotExist:
        tests = []
    
    return render(request, "doctor/test_history.html", {
        'tests': tests
    })

@login_required(login_url='doctor:doctor')
def create_test(request):
    context = {}
    if request.method == 'POST':
        try:
            # Validate age
            patient_age = request.POST.get('patient_age')
            if not patient_age:
                messages.error(request, 'Patient age is required')
                return render(request, "doctor/create_test.html", context)
            
            try:
                patient_age = int(patient_age)
                if patient_age < 0 or patient_age > 120:
                    messages.error(request, 'Patient age must be between 0 and 120')
                    return render(request, "doctor/create_test.html", context)
            except ValueError:
                messages.error(request, 'Invalid age value')
                return render(request, "doctor/create_test.html", context)

            doctor = Doctor.objects.get(username=request.user.username)
            
            # Create the test
            test = Test.objects.create(
                doctor=doctor,
                patient_age=patient_age,
                language=request.POST.get('language'),
                voice=request.POST.get('voice'),
                font_size=request.POST.get('font_size'),
                font_type=request.POST.get('font_type')
            )
            
            # Generate test link
            test_link = request.build_absolute_uri(reverse('runtest:start_test', kwargs={'test_id': test.id}))
            
            # Add test link to context
            context['test'] = test
            context['test_link'] = test_link
            context['show_link'] = True
            
        except Doctor.DoesNotExist:
            messages.error(request, 'Doctor not found')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    context['language_choices'] = [
        ('English', 'English'),
        ('German', 'German')
    ]

    return render(request, "doctor/create_test.html", context)