# urls.py
"""
URL configuration for project_approval_system project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from .views import home  # import dashboard


urlpatterns = [
    path('admin/', admin.site.urls),

    # Public home page
    path('', home, name='home'),

    # Dashboard (after login)
    path('dashboard/', include('dashboard.urls')),

    # Accounts (login, register, logout)
    path('', include('accounts.urls')),

    # Submissions (urls related to Project Requests)
    path('submissions/', include('submissions.urls')),

    # Approvals (urls related to Project Approvals)
    path('approvals/', include('approvals.urls')),

    path('projects/', include('projects.urls'))
]

handler404 = 'project_approval_system.views.error_404'
handler500 = 'project_approval_system.views.error_500'
