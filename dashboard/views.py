# dashboard/views.py

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count

from submissions.models import ProjectRequest

# Create your views here.
# Dashboard page (only accessible to logged-in users)
@login_required
def dashboard_view(request):
    try:
        projects = ProjectRequest.objects.filter(created_by = request.user).values('title','status','priority','created_at')
        counts = {item['status']: item['count'] for item in projects.values('status').annotate(count=Count('status'))}
        context = {
            'projects': projects,
            'pending_count': counts.get('pending', 0),
            'approved_count': counts.get('approved', 0),
            'denied_count': counts.get('denied', 0),
        }
    except Exception:
        messages.error(request, 'Unable to load your projects. Please try again later.')
        context = {
            'projects': [],
            'pending_count': 0,
            'approved_count': 0,
            'denied_count': 0,
        }

    return render(request, "dashboard/dashboard.html", context)