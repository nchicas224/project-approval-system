# dashboard/tests.py
import pytest
from django.urls import reverse
from django.contrib.auth.models import User
from submissions.models import ProjectRequest

# Create your tests here.

@pytest.mark.django_db
class TestDashboardView:
    def test_requires_login(self, client):
        response = client.get(reverse('dashboard'))
        assert response.status_code == 302
        assert '/login' in response.url

    def test_returns_200_for_logged_in_user(self, logged_in_client):
        response = logged_in_client.get(reverse('dashboard'))
        assert response.status_code == 200

    def test_shows_user_projects(self, logged_in_client, user):
        ProjectRequest.objects.create(title='My Project', description='d', created_by=user)
        response = logged_in_client.get(reverse('dashboard'))
        assert b'My Project' in response.content

    def test_context_has_counts(self, logged_in_client, user):
        ProjectRequest.objects.create(title='P1', description='d', created_by=user, status='pending')
        ProjectRequest.objects.create(title='P2', description='d', created_by=user, status='approved')
        ProjectRequest.objects.create(title='P3', description='d', created_by=user, status='denied')

        response = logged_in_client.get(reverse('dashboard'))
        assert response.context['pending_count'] == 1
        assert response.context['approved_count'] == 1
        assert response.context['denied_count'] == 1