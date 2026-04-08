import pytest
from django.contrib.auth.models import User
from submissions.models import ProjectRequest

@pytest.mark.django_db
def test_create_project_request():
    user = User.objects.create(username='testuser')

    req = ProjectRequest.objects.create(
        title='Test Request',
        description='Test Description',
        created_by=user,
        assigned_to=user
    )

    assert req.title == 'Test Request'
    assert req.description == 'Test Description'
    assert req.status == 'pending'
    assert req.priority == 'low'
    assert req.created_by == user
    assert req.assigned_to == user