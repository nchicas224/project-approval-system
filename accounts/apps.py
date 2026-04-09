# accounts/apps.py

# App configuration for the accounts app

from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'

    # Load signals when app starts
    def ready(self):
        import accounts.models