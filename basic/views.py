from django.shortcuts import render
from django.http import HttpResponse

def index(request):
    return HttpResponse("Hello, world. You're at the basic index.")

def doctor(request):
    return render(request, "basic/doctor.html")

def test(request):
    return render(request, "basic/test.html")

def admin(request):
    return render(request, "basic/admin.html")