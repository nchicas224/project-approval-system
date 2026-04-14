# accounts.py/tests/test_views.py

# Tests for the accounts app views (registration, login, etc.)

import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from accounts.models import UserProfile

User = get_user_model()

@pytest.mark.django_db
class TestRegistrationView:

    def test_register_view_creates_user(self, client):
        url = reverse('register')

        # Simulate registration from POST request
        response = client.post(url, {
            'username': 'testuser',
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'test@example.com',
            'password': 'password123',
            'password_confirm': 'password123',
            'phone': '123456789'
        })

        # verify redirect to login page after registration
        assert response.status_code == 302
        assert response.url == '/login'

        # verify User and UserProfile created with the correct data
        user = User.objects.get(username='testuser')

        assert user.first_name == 'Test'
        assert user.userprofile.phone == '123456789'

@pytest.mark.django_db
class TestLoginView:
    def test_valid_login_redirects_to_dashboard(self, client):
        User.objects.create_user(username='testuser', password='password123')
        response = client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'password123',
        })
        assert response.status_code == 302
        assert response.url == '/dashboard'