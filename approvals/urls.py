# approvals/urls.py

from django.urls import path

from approvals.views import approvals_list

urlpatterns = [
    path('', approvals_list, name='approvals_list')
]