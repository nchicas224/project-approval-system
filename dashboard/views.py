# dashboard/views.py

from django.shortcuts import render
from django.contrib.auth.decorators import login_required

# Create your views here.
# Dashboard page (only accessible to logged-in users)
@login_required
def dashboard_view(request):
    return render(request, "dashboard/dashboard.html")