# dashboard/views.py

from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from submissions.models import ProjectRequest

# Create your views here.
# Dashboard page (only accessible to logged-in users)
@login_required
def dashboard_view(request):
    projects = ProjectRequest.objects.filter(created_by = request.user)
    return render(request, "dashboard/dashboard.html", {'projects': projects})