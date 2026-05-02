# submissions/urls.py

# URL routing for the accounts app
from django.urls import path

from projects.views import submit_task_action
from .views import (
    submit_task,
    submit_project_creation_request
)

# URL Patterns

urlpatterns = [
    path(
        'projects/<int:project_id>/tasks/submit/',
        submit_task,
        name='submit_task'
    ),
    path(
        'projects/submit/',
        submit_project_creation_request,
        name='submit_project_creation_request'
    )
]