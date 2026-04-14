# accounts.py/tests/test_forms.py
import pytest

from accounts.forms import LoginForm, RegistrationForm
from django.contrib.auth.models import User

class TestLoginForm:
    def test_valid_data(self):
        form = LoginForm(data={'username': 'testuser', 'password': 'password'})
        assert form.is_valid()

    def test_missing_username(self):
        form = LoginForm(data={'username': '', 'password': 'password'})
        assert not form.is_valid()
        assert 'username' in form.errors

    def test_missing_password(self):
        form = LoginForm(data={'username': 'testuser', 'password': ''})
        assert not form.is_valid()
        assert 'password' in form.errors

@pytest.mark.django_db
class TestRegistrationForm:
    def test_valid_data(self):

        form = RegistrationForm(data={
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'test@example.com',
            'phone': '123456789',
            'username': 'testuser',
            'password': 'password123',
            'password_confirm': 'password123'
        })

        assert form.is_valid()
    
    def test_password_mismatch(self):
        form = RegistrationForm(data={
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'test@example.com',
            'phone': '123456789',
            'username': 'testuser',
            'password': 'password123',
            'password_confirm': 'password456'
        })
    
    @pytest.mark.django_db
    def test_duplicate_username(self):
        User.objects.create_user(username='existing', password='pass')
        form = RegistrationForm(data={
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'test@example.com',
            'phone': '1234567890',
            'username': 'existing',
            'password': 'password123',
            'password_confirm': 'password123',
        })
        assert not form.is_valid()
        assert 'username' in form.errors
        
    def test_missing_required_fields(self):
        form = RegistrationForm(data={})
        assert not form.is_valid()
        for field in ['first_name', 'last_name', 'email', 'phone', 'username', 'password', 'password_confirm']:
            assert field in form.errors