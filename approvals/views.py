from http.client import HTTPResponse

from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from submissions.models import ProjectRequest
# Create your views here.

def is_manager_or_admin(user):
    return user.userprofile.role in ('manager', 'admin')

@login_required
def approvals_list(request):
    if not is_manager_or_admin(request.user):
        messages.error(request, 'You do not have permission to view approvals.')
        return redirect('/dashboard/')

    try:
        projects = ProjectRequest.objects.filter(status ='pending').select_related('created_by').order_by('created_at')
    
    except Exception:
        messages.error(request, 'Unable to load pending requests. Please try again later.')
        projects = []
    
    return render(request, 'approvals_list.html', {'projects': projects})

@login_required
def handle_approval(request, pk):
    if not is_manager_or_admin(request.user):
        messages.error(request, 'You do not have permission to view approvals.')
        return redirect('/dashboard/')
    
    if request.method != 'POST':
        return redirect('/approvals/')
    
    try:
        project = get_object_or_404(ProjectRequest, pk=pk)
        action = request.POST.get('action')

        if action == 'approve':
            project.status = 'approved'
            messages.success(request, f'"{project.title}" has been approved.')
        elif action == 'deny':
            project.status = 'denied'
            messages.error(request, f'"{project.title}" has been denied.')
        else:
            messages.error(request, 'Invalid action.')
            return redirect('/approvals/')
        project.save()
    except Exception:
        messages.error(request, 'An error occurred. Please try again.')
    
    return redirect('/approvals/')
    
@login_required
def handle_open_projects(request):
    return redirect('/approvals/')