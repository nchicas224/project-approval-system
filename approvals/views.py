
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.utils import timezone

from project_approval_system.analytics import log_event
from submissions.models import (
    Task,
    ProjectCreationRequest,
    Project,
    ProjectAssignment
)
# Create your views here.

def is_manager_or_admin(user):
    return user.userprofile.role in ('manager', 'admin')

def project_creation_requests():
    return ProjectCreationRequest.objects.select_related(
        'requested_by',
        'reviewed_by',
    ).order_by('created_at')

def get_pending_project_requests_for(user):
    requests = project_creation_requests().filter(
        status='pending',
        approved_project__isnull=True,
    )

    if is_manager_or_admin(user):
        return requests
    
    return requests.filter(requested_by=user)

def get_denied_project_requests_for(user):
    requests = project_creation_requests().filter(
        status='denied',
        approved_project__isnull=True,
    )

    if is_manager_or_admin(user):
        return requests
    
    return requests.filter(requested_by=user)

@login_required
def project_approvals_list(request):
    context = {
        'pending_projects': get_pending_project_requests_for(request.user),
        'denied_projects': get_denied_project_requests_for(request.user),
    }
    
    return render(request, 'project_approvals_list.html', context)

def update_project_creation_status(request, project_request, action):
    # Project creation requests are single-use; prevent duplicate project creation.
    if project_request.status != "pending" or project_request.approved_project_id is not None:
        messages.error(request, "This project request has already been handled.")
        return

    # MVP rule: admins review project requests through Django admin, not this workflow.
    if request.user.userprofile.role == 'admin':
        messages.error(request, 'Unable to handle request: If you are an admin, please use the admin portal.')
        return

    if action == 'denied':
        project_request.status = action
        project_request.reviewed_by = request.user
        project_request.reviewed_at = timezone.now()
        project_request.save()
        log_event(
            'project_creation_request_denied',
            request.user,
            project_request_id=project_request.pk,
            project_title=project_request.title,
        )
        messages.success(request, f"Project({project_request.title}): denied!")
        return
    
    if action == 'approved':
        with transaction.atomic():
            project = Project.objects.create(
                title=project_request.title,
                description=project_request.description,
                created_by=project_request.requested_by,
            )

            # Manager assignment
            ProjectAssignment.objects.get_or_create(
                project=project,
                user=request.user,
                defaults={
                    'role': 'manager',
                    'assigned_by': request.user
                }
            )

            # User assignment
            if project.created_by != request.user:
                ProjectAssignment.objects.get_or_create(
                    project=project,
                    user=project.created_by,
                    defaults={
                        'role':'user',
                        'assigned_by':request.user
                    }
                )

            project_request.status = action
            project_request.approved_project = project
            project_request.reviewed_by = request.user
            project_request.reviewed_at = timezone.now()
            project_request.save()
            log_event(
                'project_creation_request_approved',
                request.user,
                project_request_id=project_request.pk,
                project_id=project.pk,
                project_title=project.title,
                requested_by_id=project.created_by_id,
            )
            messages.success(request, f"Project({project_request.title}): approved!")
        return
    
@login_required
def handle_approval(request, pk):
    if not is_manager_or_admin(request.user):
        messages.error(request, 'You do not have permission to view approvals.')
        return redirect('/dashboard/')
    
    if request.method != 'POST':
        return redirect('project_approvals_list')
    
    try:
        project_request = get_object_or_404(ProjectCreationRequest, pk=pk)
        action = request.POST.get('action')

        update_project_creation_status(request, project_request, action)
    except Exception:
        messages.error(request, 'An error occurred. Please try again.')
    
    return redirect('project_approvals_list')
    
