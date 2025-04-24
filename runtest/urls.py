from django.urls import path
from . import views

app_name = "runtest"

urlpatterns = [
    path('create_test/<str:doctor_username>', views.create_test, name='create_test'),
    path("start/<int:test_id>/", views.start_test, name="start_test"),
    path("configure/<int:test_id>/", views.configuration, name="configuration"),
    path("instructions/<int:test_id>/", views.instructions, name="instructions"),
    path("practice/<int:test_id>/", views.practice, name="practice"),
    path('test/<int:test_id>/', views.test, name='test'),
    path("test_complete/<int:test_id>/", views.test_complete, name="test_complete"),
    path("countdown/<int:test_id>/<str:phase>/", views.countdown, name="countdown"),
    path("next/<int:test_id>/<int:stimulus_id>/", views.next_stimulus, name="next_stimulus"),
    path("display/<int:test_id>/<int:stimulus_id>/", views.display_stimulus, name="display_stimulus"),
    path("respond/<int:test_id>/<int:stimulus_id>/", views.collect_response, name="collect_response"),
    path("save_response/<int:test_id>/<int:stimulus_id>/", views.save_response, name="save_response"),
    path("practice_digits_complete/<int:test_id>/", views.practice_digits_complete, name="practice_digits_complete"),
    path("test_digits_complete/<int:test_id>/", views.test_digits_complete, name="test_digits_complete"),
    path("practice_mixed_complete/<int:test_id>/", views.practice_mixed_complete, name="practice_mixed_complete"),
    path('test/<int:test_id>/summary/', views.results_summary, name='results_summary'),
]