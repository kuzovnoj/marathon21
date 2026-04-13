# src/api/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('robinson_cruise', views.robinson_cruise, name='robinson_cruise'),
]