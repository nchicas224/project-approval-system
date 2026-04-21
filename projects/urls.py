from django.urls import path

from .views import (
    list_active_projects,
    manage_project_users,
    get_project_details,
)

urlpatterns = [
    path('', list_active_projects, name='active_projects'),
    # Manage users per project (as manager)
    path('<int:project_id>/users/', manage_project_users, name='manage_project_users'),
    path('<int:project_id>/details/', get_project_details, name='get_project_details')
]