from django.shortcuts import render
from django.http import HttpResponse

# Create your views here.


def index(request):
    return HttpResponse("Hello, world. You're at the basic index.")

def doctor(request):
    return HttpResponse("Hello, world. You're at the doctor index.")

def test(request):
    return render(request, "basic/test.html")