from django.shortcuts import redirect, render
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
    
    return render(request, 'approvals/approvals_list.html', {'projects': projects})

