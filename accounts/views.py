from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from .models import UserProfile

# Create your views here.

# Handle user login
def login_view(request):
    if request.method == "POST":

        # Get form data
        username = request.POST.cleraget('username')
        password = request.POST.get('password')

        # Authenticate user credentials
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)  # log user in
            return redirect('/dashboard')  # redirect to dashboard after login
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})

    return render(request, 'login.html')


# Handle user registration
def register_view(request):
    if request.method == "POST":

        # Get form data
        username = request.POST.get('username')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        password = request.POST.get('password')
        phone = request.POST.get('phone')

        # Check if username already exists
        if User.objects.filter(username=username).exists():
            return render(request, 'register.html', {'error': 'Username already exists'})

        # Create user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name
        )

        # Save phone to profile (Added fallback to signal timing issues)
        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.phone = phone
        profile.save()

        return redirect('/login')

    return render(request, 'register.html')


# Handle user logout
def logout_view(request):
    logout(request)  # clear session
    return redirect('/')  # redirect to public home
