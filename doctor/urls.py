from django.urls import path
from . import views

app_name = "doctor"

urlpatterns = [
    path("", views.index, name="index"),
    path("doctor/", views.doctor, name="doctor"),
    path("test/", views.test, name="test"),
    path("login/", views.login, name="login"),
    path("homepage/", views.homepage, name="homepage"),
    path("test-history/", views.test_history, name="test_history"),
    path("create-test/", views.create_test, name="create_test"),
    path("test-statistics/<uuid:test_id>/", views.test_statistics, name="test_statistics"),
    path("create-test/", views.create_test, name = "create_test"),
    path('create-test/', views.create_test, name='create_test'),
    path('send_email/', views.send_email, name='send_email'),
    path('export_test/<uuid:test_id>/', views.export_test, name='export_test'),

]
