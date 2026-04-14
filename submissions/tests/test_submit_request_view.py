import pytest
from django.urls import reverse
from django.contrib.auth.models import User
from submissions.models import ProjectRequest

@pytest.mark.django_db
def test_submit_request_get(client, django_user_model):
    user = django_user_model.objects.create_user(
        username='testuser',
        password='password'
    )

    client.login(username='testuser', password='password')

    url = reverse('submit_request')
    response = client.get(url)

    assert response.status_code == 200

@pytest.mark.django_db
def test_submit_request_post_creates_object(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="testuser",
        password="password"
    )

    client.login(username="testuser", password="password")

    url = reverse('submit_request')
    response = client.post(url, {
        'title': 'Test Request',
        'description': 'Test Description',
        'priority': 'low',

    })

    assert response.status_code == 302 #redirect
    assert ProjectRequest.objects.count() == 1

    req = ProjectRequest.objects.get()

    # Core behavior
    assert req.title == 'Test Request'
    assert req.created_by == user
    assert req.assigned_to == user

    # Defensive checks
    assert req.status == 'pending'
    assert req.priority == 'low'
    
@pytest.mark.django_db
def test_submit_request_requires_login(client):
    url = reverse('submit_request')

    response = client.get(url)

    assert response.status_code == 302
    assert '/login' in response.url