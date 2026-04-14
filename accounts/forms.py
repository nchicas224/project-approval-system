# accounts/forms.py

from django import forms
from django.contrib.auth.models import User

INPUT_CLASSES = 'w-full border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500'

class LoginForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': INPUT_CLASSES, 'id': 'username'}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': INPUT_CLASSES, 'id': 'password'}),
    )


class RegistrationForm(forms.Form):
    
    first_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': INPUT_CLASSES, 'id': 'first_name'}),
    )

    last_name = forms.CharField(
        max_length=30,
        widget=forms.TextInput(attrs={'class': INPUT_CLASSES, 'id': 'last_name'}),
    )

    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': INPUT_CLASSES, 'id': 'email'}),
    )

    phone = forms.CharField(
       max_length=15,
       widget=forms.TextInput(attrs={'class': INPUT_CLASSES, 'id': 'phone'}),
    )
    
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': INPUT_CLASSES, 'id': 'username'}),
    )

    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': INPUT_CLASSES, 'id': 'password'}),
    )

    password_confirm = forms.CharField(
        label='Confirm Password',
        widget=forms.PasswordInput(attrs={'class': INPUT_CLASSES, 'id': 'password_confirm'}),
    )

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('Username already exists.')
        return username
    
    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')
        if password and password_confirm and password != password_confirm:
            self.add_error('password_confirm', 'Passwords do not match.')
        return cleaned_data