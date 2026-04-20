import pytest
from django.contrib.auth.models import User
from submissions.models import ProjectRequest, Project

@pytest.mark.django_db
def test_create_project_request():
    user = User.objects.create(username='testuser')

    project = Project.objects.create(title='Test Project', description='Test', created_by=user)
    req = ProjectRequest.objects.create(
        title='Test Request',
        description='Test Description',
        created_by=user,
        project=project
    )

    assert req.title == 'Test Request'
    assert req.description == 'Test Description'
    assert req.status == 'pending'
    assert req.priority == 'low'
    assert req.created_by == user