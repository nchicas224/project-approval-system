from django.urls import path

from .views import (
    add_project_comment,
    add_task_comment,
    assign_project_user,
    list_active_projects,
    manage_project_users,
    get_project_details,
    get_task_details,
    mark_project_complete,
    mark_task_complete,
    submit_task_action,
    unassign_project_user,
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
        '<int:project_id>/users/assign/',
        assign_project_user,
        name='assign_project_user'
        ),
    path(
        '<int:project_id>/users/<int:assignment_id>/unassign/',
        unassign_project_user,
        name='unassign_project_user'
        ),
    path(
        '<int:project_id>/details/',
        get_project_details,
        name='get_project_details'
        ),
    path(
        '<int:project_id>/comments/add/',
        add_project_comment,
        name='add_project_comment'
        ),
    path(
        '<int:project_id>/tasks/<int:task_id>/details/',
        get_task_details,
        name='get_task_details'
        ),
    path(
        '<int:project_id>/tasks/<int:task_id>/comments/add/',
        add_task_comment,
        name='add_task_comment'
        ),
    path(
        '<int:project_id>/tasks/<int:task_id>/action/',
        submit_task_action,
        name='submit_task_action'
    ),
    path(
        '<int:project_id>/complete/',
        mark_project_complete,
        name='mark_project_complete'
    ),
    path(
        '<int:project_id>/tasks/<int:task_id>/complete/',
        mark_task_complete,
        name='mark_task_complete'
    ),
]
