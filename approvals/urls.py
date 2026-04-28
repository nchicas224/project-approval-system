# approvals/urls.py

from django.urls import path

from approvals.views import project_approvals_list, handle_approval

urlpatterns = [
    path('projects/pending/', project_approvals_list, name='project_approvals_list'),
    path('<int:pk>/action/', handle_approval, name='handle_approval'),
]