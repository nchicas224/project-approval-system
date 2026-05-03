# submissions/views.py

from django.shortcuts import render,redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.contrib import messages
from django.utils import timezone
from django.db import transaction

from project_approval_system.analytics import log_event
from submissions.models import Project, ProjectAssignment

from .forms import TaskForm, ProjectCreationRequestForm


# Create your views here.
@login_required
def submit_task(request: HttpRequest, project_id) -> HttpResponse:
    project = get_object_or_404(Project, pk=project_id)
    
    form = TaskForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        try:
            task = form.save(commit=False)
            task.project = project
            task.created_by = request.user
            task.save()
            log_event(
                'task_submitted',
                request.user,
                project_id=project.pk,
                task_id=task.pk,
                task_title=task.title,
                priority=task.priority,
            )
    
            messages.success(request, 'Task request submitted successfully!')
            return redirect('get_project_details', project_id=project.pk)
        
        except Exception:
            messages.error(request, 'There was an error submitting your request. Please try again.')
    
    return render(request, 'submissions/task_form.html', {
        'form': form,
        'project': project
        })


def assign_project_manager(project, user):
    assignment, _ = ProjectAssignment.objects.get_or_create(
        project=project,
        user=user,
        defaults={
            'role': 'manager',
            'assigned_by': user
        },
    )

    if assignment.role != 'manager':
        assignment.role = 'manager'
        assignment.assigned_by = user
        assignment.save()

@login_required
def submit_project_creation_request(request):
    form = ProjectCreationRequestForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        try:
            project_creation_request = form.save(commit=False)
            project_creation_request.requested_by = request.user

            role = request.user.userprofile.role

            if role == 'manager':
                with transaction.atomic():
                    project = Project.objects.create(
                        title=project_creation_request.title,
                        description=project_creation_request.description,
                        created_by=request.user,
                    )

                    assign_project_manager(project, request.user)

                    project_creation_request.approved_project = project
                    project_creation_request.reviewed_by = request.user
                    project_creation_request.reviewed_at = timezone.now()
                    project_creation_request.status = 'approved'
                    project_creation_request.save()
                    log_event(
                        'project_created_by_manager',
                        request.user,
                        project_id=project.pk,
                        project_request_id=project_creation_request.pk,
                        project_title=project.title,
                    )

                messages.success(request, 'Project successfully created!')
            else:
                project_creation_request.save()
                log_event(
                    'project_creation_requested',
                    request.user,
                    project_request_id=project_creation_request.pk,
                    project_title=project_creation_request.title,
                )
                messages.success(request, 'Project successfully requested!')
            
            return redirect('active_projects')
        
        except Exception as e:
            messages.error(request, 'There was an error submitting your Project Request. Please try again.')

    return render(request, 'submissions/project_creation_form.html', {'form': form})

