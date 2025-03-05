from django.urls import path
from . import views

app_name="basic"

urlpatterns = [
	path("", views.index, name="index"),
    path("doctor/", views.doctor, name="doctor"),
	path("test/", views.test, name="test"),
    path("admin/", views.admin, name="admin"),
]
