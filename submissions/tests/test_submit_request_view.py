import pytest
from django.contrib.auth.models import User
from django.urls import reverse

from submissions.models import Project, ProjectAssignment, Task


@pytest.mark.django_db
def test_submit_task_get(client, django_user_model):
    
    user = django_user_model.objects.create_user(
        username="testuser",
        password="password",
    )
    project = Project.objects.create(
        title="Warehouse Cleanup",
        description="Organize inventory and tools",
        created_by=user,
    )
    ProjectAssignment.objects.create(
        project=project,
        user=user,
        assigned_by=user,
    )

    client.login(username="testuser", password="password")

    url = reverse("submit_task", args=[project.pk])
    response = client.get(url)

    assert response.status_code == 200


@pytest.mark.django_db
def test_submit_task_post_creates_object(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="testuser",
        password="password",
    )
    project = Project.objects.create(
        title="Warehouse Cleanup",
        description="Organize inventory and tools",
        created_by=user,
    )

    client.login(username="testuser", password="password")

    url = reverse("submit_task", args=[project.pk])
    response = client.post(
        url,
        {
            "title": "Empty Toolbox Cabinet",
            "description": "Empty out all of the tools your drawers and lay them on the ground.",
            "priority": "low",
        },
    )

    assert response.status_code == 302
    assert Task.objects.count() == 1

    task_obj = Task.objects.get()

    assert task_obj.project == project
    assert task_obj.title == "Empty Toolbox Cabinet"
    assert task_obj.description == "Empty out all of the tools your drawers and lay them on the ground."
    assert task_obj.created_by == user
    assert task_obj.status == "pending"
    assert task_obj.priority == "low"
    assert task_obj.is_completed is False


@pytest.mark.django_db
def test_submit_task_requires_login(client):
    url = reverse("submit_task", args=[1])

    response = client.get(url)

    assert response.status_code == 302
    assert "/login" in response.url
