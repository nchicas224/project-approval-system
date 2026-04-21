# submissions/urls.py

# URL routing for the accounts app
from django.urls import path
from .views import (
    submit_request,
    submit_project_creation_request
)

# URL Patterns

urlpatterns = [
    path(
        'tasks/submit/',
        submit_request,
        name='submit_request'
    ),
    path(
        'projects/submit/',
        submit_project_creation_request,
        name='submit_project_creation_request'
    )
]