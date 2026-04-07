# Tests for the accounts app views (registration, login, etc.)

import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from accounts.models import UserProfile

User = get_user_model()

@pytest.mark.django_db
def test_register_view_creates_user(client):
    url = reverse('register')

    response = client.post(url, {
        'username': 'testuser',
        'first_name': 'Test',
        'last_name': 'User',
        'email': 'test@example.com',
        'password': 'password123',
        'phone': '123456789'
    })

    assert response.status_code == 302
    assert response.url == '/login'

    user = User.objects.get(username='testuser')
    profile = UserProfile.objects.get(user=user)

    assert profile.phone == '123456789'