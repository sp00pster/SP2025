from django.urls import path
from . import views

app_name = "runtest"

urlpatterns = [
    path('create_test/<str:doctor_username>', views.create_test, name='create_test'),
    path('start_test/<uuid:test_id>/', views.start_test, name='start_test'),
    path("configure/<uuid:test_id>/", views.configuration, name="configuration"),
    path("instructions/<uuid:test_id>/", views.instructions, name="instructions"),
    path("practice/<uuid:test_id>/", views.practice, name="practice"),
    path('test/<uuid:test_id>/', views.test, name='test'),
    path("test_complete/<uuid:test_id>/", views.test_complete, name="test_complete"),
    path("countdown/<uuid:test_id>/<str:phase>/", views.countdown, name="countdown"),
    path("next/<uuid:test_id>/<int:stimulus_id>/", views.next_stimulus, name="next_stimulus"),
    path("display/<uuid:test_id>/<int:stimulus_id>/", views.display_stimulus, name="display_stimulus"),
    path("respond/<uuid:test_id>/<int:stimulus_id>/", views.collect_response, name="collect_response"),
    path("save_response/<uuid:test_id>/<int:stimulus_id>/", views.save_response, name="save_response"),
    path("practice_digits_complete/<uuid:test_id>/", views.practice_digits_complete, name="practice_digits_complete"),
    path("test_digits_complete/<uuid:test_id>/", views.test_digits_complete, name="test_digits_complete"),
    path("practice_mixed_complete/<uuid:test_id>/", views.practice_mixed_complete, name="practice_mixed_complete"),
]