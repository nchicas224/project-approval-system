from django.db import IntegrityError
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpRequest
from .models import UserProfile
from .forms import *

# Create your views here.

# Handle user login
def login_view(request: HttpRequest) -> HttpRequest:
    
    if request.method == "POST":
        form = LoginForm(request.POST)

        if form.is_valid():

            try:
                user = authenticate(
                    request,
                    username=form.cleaned_data['username'],
                    password=form.cleaned_data['password'],
                )

                if user is not None:
                    login(request, user)
                    return redirect('/dashboard')
                
                else:
                    form.add_error(None, 'Invalid credentials')

            except Exception:
                messages.error(request, 'An unexpected error occurred. Please try again.')

    else:
        form = LoginForm()

    return render(request, 'login.html', {'form': form})


# Handle user registration
def register_view(request):

    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():

            try:
                user = User.objects.create_user(
                    username=form.cleaned_data['username'],
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['password'],
                    first_name=form.cleaned_data['first_name'],
                    last_name=form.cleaned_data['last_name'],
                )

                profile, _ = UserProfile.objects.get_or_create(user=user)
                profile.phone = form.cleaned_data['phone']
                profile.save()

                return redirect('/login')
            
            except IntegrityError:
                form.add_error('username', 'This username is no longer available.')
                
            except Exception:
                messages.error(request, 'An unexpected error occurred. Please try again.')
        
    else:
        form = RegistrationForm()

    return render(request, 'register.html', {'form': form})



# Handle user logout
def logout_view(request):
    logout(request)  # clear session
    return redirect('/')  # redirect to public home
