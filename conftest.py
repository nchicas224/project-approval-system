import pytest

from django.contrib.auth.models import User
from accounts.models import UserProfile

@pytest.fixture
def user(db):
    user = User.objects.create_user(username="testuser", password="password123")
    return user

@pytest.fixture
def manager(db):
    user = User.objects.create_user(username='manager', password='password123')
    user.userprofile.role = 'manager'
    user.userprofile.save()
    return user


@pytest.fixture
def logged_in(client, user):
    client.login(username='testuser', password='password123')
    return client


@pytest.fixture
def manager_client(client, manager):
    client.login(username='manager', password='password123')
    return client