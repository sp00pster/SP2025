from django.shortcuts import render, redirect
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib import messages
from django.urls import reverse
from doctor.models import Doctor, Notification
from runtest.models import Test, Result, Configuration
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required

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
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            try:
                doctor = Doctor.objects.get(username=username)
                auth_login(request, user)
                return redirect('basic:homepage')
            except Doctor.DoesNotExist:
                messages.error(request, 'Username and password do not match')
                return render(request, 'basic/doctor.html', {
                    'username': username,
                    'password': password
                })
        else:
            messages.error(request, 'Username and password do not match')
            return render(request, 'basic/doctor.html', {
                'username': username,
                'password': password
            })
    
    return redirect('basic:doctor')

def logout(request):
    auth_logout(request)
    return redirect('basic:doctor')

@login_required(login_url='basic:doctor')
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
    
    return render(request, "basic/homepage.html", {
        'username': request.user.username,
        'notifications': notifications,
        'completed_tests': completed_tests,
        'pending_tests': pending_tests,
        'results': results
    })

@login_required(login_url='basic:doctor')
def test_history(request):
    try:
        doctor = Doctor.objects.get(username=request.user.username)
        tests = Test.objects.filter(doctor=doctor).order_by('-created_time')
    except Doctor.DoesNotExist:
        tests = []
    
    return render(request, "basic/test_history.html", {
        'tests': tests
    })
