from django.urls import path

from .views import (
    list_active_projects,
    manage_project_users,
    get_project_details,
    get_task_details,
    submit_task_action
)

urlpatterns = [
    path('', list_active_projects, name='active_projects'),
    # Manage users per project (as manager)
    path(
        '<int:project_id>/users/',
        manage_project_users,
        name='manage_project_users'
        ),
    path(
        '<int:project_id>/details/',
        get_project_details,
        name='get_project_details'
        ),
    path(
        '<int:project_id>/tasks/<int:task_id>/details/',
        get_task_details,
        name='get_task_details'
        ),
    path(
        '<int:project_id>/tasks/<int:task_id>/action/',
        submit_task_action,
        name='submit_task_action'
    ),
]
