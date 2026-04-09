# submissions/urls.py

# URL routing for the accounts app
from django.urls import path
from .views import submit_request

# URL Patterns

urlpatterns = [
    path('submit/', submit_request, name='submit_request')
]