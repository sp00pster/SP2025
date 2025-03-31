from django.urls import path
from . import views

app_name="runtest"

urlpatterns = [
    path("sample_display/<int:value>", views.sample_display, name="sample_display"),
    #parameter is Test ID; will use associated configuration

    #partials
    path("character_display", views.character_display, name="character_display"),
    path("alpha_button/", views.alpha_button, name="alpha_button"),
    path("numeric_button/", views.numeric_button, name="numeric_button"),
    
    path("start/<int:test_id>/", views.start_test, name="start_test"),
    path("configure/<int:test_id>/", views.configuration, name="configuration"),
    path("instructions/<int:test_id>/", views.instructions, name="instructions"),
    path("practice/<int:test_id>/", views.practice, name="practice"),
    path("practice_complete/<int:test_id>/", views.practice_complete, name="practice_complete"),
    path("test_complete/<int:test_id>/", views.test_complete, name="test_complete"),
] 