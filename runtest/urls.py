from django.urls import path
from . import views

app_name="runtest"

urlpatterns = [
    path("sample_display/<int:value>", views.sample_display, name="sample_display"),
    #parameter is Test ID; will use associated configuration

    path("show_stimulus/", views.show_stimulus, name="show_stimulus"),
    path("show_stimuli", views.show_stimuli, name="show_stimuli"),

    #partials
    path("character_display", views.character_display, name="character_display"),
    path("alpha_button/", views.alpha_button, name="alpha_button"),
    path("numeric_button/", views.numeric_button, name="numeric_button"),
    
    path('create_test/<str:doctor_username>', views.create_test, name='create_test'),
    path("start/<int:test_id>/", views.start_test, name="start_test"),
    path("configure/<int:test_id>/", views.configuration, name="configuration"),
    path("instructions/<int:test_id>/", views.instructions, name="instructions"),
    path("practice/<int:test_id>/", views.practice, name="practice"),
    path("practice_complete/<int:test_id>/", views.practice_complete, name="practice_complete"),
    path('test/<int:test_id>/', views.test, name='test'),
    path("test_complete/<int:test_id>/", views.test_complete, name="test_complete"),
    
    path("countdown/<int:test_id>/<str:stimulus_type>/", views.countdown, name="countdown"),
    path("next/<int:test_id>/<int:stimulus_id>/", views.next_stimulus, name="next_stimulus"),
    path("display/<int:test_id>/<int:stimulus_id>/", views.display_stimulus, name="display_stimulus"),
    path("respond/<int:test_id>/<int:stimulus_id>/", views.collect_response, name="collect_response"),
    path("save_response/<int:test_id>/<int:stimulus_id>/", views.save_response, name="save_response"),

] 