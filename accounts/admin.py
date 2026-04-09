# accounts/admin.py

from django.contrib import admin
from .models import UserProfile

# Register your models here.

# Register UserProfile so it shows up in Django admin panel
admin.site.register(UserProfile)