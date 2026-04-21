import pytest
from django.contrib.auth.models import User
from django.urls import reverse

from submissions.models import Project, ProjectRequest


@pytest.mark.django_db
def test_submit_request_get(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="testuser",
        password="password",
    )

    client.login(username="testuser", password="password")

    url = reverse("submit_request")
    response = client.get(url)

    assert response.status_code == 200


@pytest.mark.django_db
def test_submit_request_post_creates_object(client, django_user_model):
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

    url = reverse("submit_request")
    response = client.post(
        url,
        {
            "project": project.pk,
            "title": "Empty Toolbox Cabinet",
            "description": "Empty out all of the tools your drawers and lay them on the ground.",
            "priority": "low",
        },
    )

    assert response.status_code == 302
    assert ProjectRequest.objects.count() == 1

    request_obj = ProjectRequest.objects.get()

    assert request_obj.project == project
    assert request_obj.title == "Empty Toolbox Cabinet"
    assert request_obj.description == "Empty out all of the tools your drawers and lay them on the ground."
    assert request_obj.created_by == user
    assert request_obj.status == "pending"
    assert request_obj.priority == "low"
    assert request_obj.is_completed is False


@pytest.mark.django_db
def test_submit_request_post_requires_project(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="testuser",
        password="password",
    )

    client.login(username="testuser", password="password")

    url = reverse("submit_request")
    response = client.post(
        url,
        {
            "title": "Missing Project",
            "description": "This should fail because no project was selected.",
            "priority": "medium",
        },
    )

    assert response.status_code == 200
    assert ProjectRequest.objects.count() == 0
    assert "This field is required." in response.content.decode()


@pytest.mark.django_db
def test_submit_request_requires_login(client):
    url = reverse("submit_request")

    response = client.get(url)

    assert response.status_code == 302
    assert "/login" in response.url
