# accounts/urls.py

# URL routing for the accounts app

from django.urls import path

from .views import login_view, register_view, logout_view

# URL Patterns

urlpatterns = [
    # User login page
    path('login/', login_view, name='login'),
    
    # New user registration page
    path('register/', register_view, name='register'),

    # Logs user out and redirects home
    path('logout/', logout_view, name='logout'),
]