# approvals/urls.py

from django.urls import path

from approvals.views import approvals_list, handle_approval

urlpatterns = [
    path('', approvals_list, name='approvals_list'),
    path('<int:pk>/action/', handle_approval, name='handle_approval')
]