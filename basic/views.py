from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.urls import reverse
from doctor.models import Doctor, Notification
from runtest.models import Test, Result

def index(request):
    return HttpResponse("Hello, world. You're at the basic index.")

def doctor(request):
    return render(request, "basic/doctor.html")

def test(request):
    return render(request, "basic/test.html")

@csrf_exempt
def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        if True:
        #if username and password:
            base_url = reverse('basic:homepage')
            return redirect(f'{base_url}?username={username}')
        else:
            messages.error(request, 'Invalid credentials')
            return redirect('basic:doctor')
    
    return redirect('basic:doctor')

@csrf_exempt
def homepage(request):
    username = request.GET.get('username', 'Doctor')  # Default to 'Doctor' if no username
    
    # Get notifications for the doctor
    try:
        doctor = Doctor.objects.get(username=username)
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
    
    return render(request, "basic/homepage.html", {
        'username': username,
        'notifications': notifications,
        'completed_tests': completed_tests,
        'pending_tests': pending_tests,
        'results': results
    })
