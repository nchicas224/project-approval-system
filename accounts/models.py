# accounts/models.py 

from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save

from django.dispatch import receiver

# Create your models here.

# Model to store additional user information (role, phone, etc.)
class UserProfile(models.Model):

    # Define role options (stored value, display name)
    ROLE_CHOICES = [
        ('user', 'User'),
        ('manager', 'Manager'),
        ('admin', 'Admin'),
    ]

    # Link profile to a single Django User
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    # Optional phone number field
    phone = models.CharField(max_length=15, blank=True)

    # User role (default is 'user')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='user')

    # Display username in admin panel
    def __str__(self):
        return self.user.username
    
# Automatically create a profile when a new User is created
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)