import pytest
from django.urls import reverse
from django.contrib.auth.models import User
from submissions.models import ProjectRequest

@pytest.mark.django_db
class TestApprovalList:
    def test_requires_login(self, client):
        response = client.get(reverse('approvals_list'))
        assert response.status_code == 302
        assert '/login' in response.url
    
    def test_regular_user_redirected(self, logged_in):
        response = logged_in.get(reverse('approvals_list'))
        assert response.status_code == 302
        assert '/dashboard/' in response.url

    def test_manager_can_access(self, manager_client):
        response = manager_client.get(reverse('approvals_list'))
        assert response.status_code == 200

@pytest.mark.django_db
class TestHandleApproval:
    def test_approve_changes_status(self, manager_client, user):
        project = ProjectRequest.objects.create(title='Test', description='d', created_by=user)
        manager_client.post(reverse('handle_approval', args=[project.pk]), {'action': 'approve'})
        project.refresh_from_db()
        assert project.status == 'approved'

    def test_deny_changes_status(self, manager_client, user):
        project = ProjectRequest.objects.create(title='Test', description='d', created_by=user)
        manager_client.post(reverse('handle_approval', args=[project.pk]), {'action': 'deny'})
        project.refresh_from_db()
        assert project.status == 'denied'
