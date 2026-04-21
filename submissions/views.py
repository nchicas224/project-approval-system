# submissions/views.py

from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.contrib import messages
from django.utils import timezone
from django.db import transaction

from submissions.models import Project, ProjectAssignment

from .forms import TaskForm, ProjectCreationRequestForm


# Create your views here.
@login_required
def submit_task(request: HttpRequest) -> HttpResponse:
    form = TaskForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        try:
            task = form.save(commit=False)
            task.created_by = request.user
            task.save()
    
            messages.success(request, 'Task request submitted successfully!')
            return redirect('dashboard')
        
        except Exception:
            messages.error(request, 'There was an error submitting your request. Please try again.')
    
    return render(request, 'submissions/task_form.html', {'form': form})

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

                    project_creation_request.approved_project = project
                    project_creation_request.reviewed_by = request.user
                    project_creation_request.reviewed_at = timezone.now()
                    project_creation_request.status = 'approved'
                    project_creation_request.save()

                    assignment, _ = ProjectAssignment.objects.get_or_create(
                        project=project,
                        user=request.user,
                        defaults={
                            'role': role,
                            'assigned_by': request.user
                        },
                    )

                    if assignment.role != 'manager':
                        assignment.role = 'manager'
                        assignment.assigned_by = request.user
                        assignment.save()

                messages.success(request, 'Project successfully created!')
            else:
                project_creation_request.save()
                messages.success(request, 'Project successfully requested!')
            
            return redirect('active_projects')
        
        except Exception as e:
            messages.error(request, 'There was an error submitting your Project Request. Please try again.')

    return render(request, 'submissions/project_creation_form.html', {'form': form})