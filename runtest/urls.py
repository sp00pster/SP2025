from django.urls import path
from . import views

app_name="runtest"

urlpatterns = [
    path("sample_display/<int:value>", views.sample_display, name="sample_display"),
    #parameter is Test ID; will use associated configuration

    #partials
    path("character_display", views.character_display, name="character_display"),
]