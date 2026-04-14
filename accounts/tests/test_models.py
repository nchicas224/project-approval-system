# accounts.py/tests/test_models.py
import pytest
from django.contrib.auth.models import User
from accounts.models import UserProfile

@pytest.mark.django_db
class TestUserProfile:
    def test_profile_created_on_user_creation(self):
        user = User.objects.create_user(username='testuser', password='pass')
        assert UserProfile.objects.filter(user=user).exists()