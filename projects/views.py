from django.http import Http404
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Prefetch

from approvals.views import is_manager_or_admin
from submissions.models import (
    Project,
    ProjectCreationRequest,
    ProjectAssignment,
    Task,
)

# Create your views here.
@login_required
def list_active_projects(request):
    # Construct queryset for Managers assigned to projects 
    manager_assignments = ProjectAssignment.objects.filter(
            role='manager'
        ).select_related('user')
    
    if is_manager_or_admin(request.user):
        is_admin = request.user.userprofile.role == 'admin'

        if is_admin:
            projects = Project.objects.filter(status='active').prefetch_related(
                Prefetch(
                    'assignments',
                    queryset=manager_assignments,
                    to_attr='manager_assignments',
                )
            )
        else:
            projects = Project.objects.filter(
                assignments__user=request.user,
                assignments__role=request.user.userprofile.role,
                status='active',
            ).prefetch_related(
                Prefetch(
                    'assignments',
                    queryset=manager_assignments,
                    to_attr='manager_assignments',
                )
            ).distinct()
        
        context = {
            'projects': projects,
             'is_manager_view': True
        }
    else:
        active_projects = Project.objects.filter(
            assignments__user=request.user,
        ).prefetch_related(
            Prefetch(
                'assignments',
                queryset=manager_assignments,
                to_attr='manager_assignments',
            )
        ).distinct()

        context = {
            'projects': active_projects,
             'is_manager_view': False,
        }
    
    return render(request, 'projects/project_list.html', context)

@login_required
def manage_project_users(request, project_id):
    project = get_object_or_404(Project, pk=project_id)

    is_project_manager = ProjectAssignment.objects.filter(
        project=project,
        user=request.user,
        role='manager',
    ).exists()

    is_admin = request.user.userprofile.role == 'admin'

    if not (is_admin or is_project_manager):
        messages.error(request, 'You do not have permission to manage users for this project.')
        return redirect('active_projects')
    
    # Pylint may throw a warning for assignments; safe to ignore.
    assignments = project.assignments.select_related('user', 'assigned_by').order_by('role', 'user__username')

    context = {
        'project': project,
        'assignments': assignments
    }

    return render(request, 'projects/manage_project_users.html', context)

@login_required
def get_project_details(request, project_id):
    project = get_object_or_404(Project, pk=project_id)

    has_project_access = ProjectAssignment.objects.filter(
        project=project,
        user=request.user,
    ).exists()

    is_admin = request.user.userprofile.role == 'admin'

    # Allow assigned users/managers to view their project tasks; admins can view any project task. If not, redirect.
    if not (has_project_access or is_admin):
        messages.error(request, 'You do not have permission to view this project.')
        return redirect('active_projects')
    
    tasks = project.tasks.select_related('created_by').order_by('-updated_at')

    context = {
        'project': project,
        'tasks': tasks,
        'is_project_manager': ProjectAssignment.objects.filter(
            project=project,
            user=request.user,
            role='manager'
        ).exists()
    }

    return render(request, 'projects/project_details.html', context)


@login_required
def get_task_details(request, project_id, task_id):
    project = get_object_or_404(Project, pk=project_id)

    has_project_access = ProjectAssignment.objects.filter(
        project=project,
        user=request.user,
    ).exists()

    is_admin = request.user.userprofile.role == 'admin'

    if not (has_project_access or is_admin):
        messages.error(request, 'You do not have permission to view this task.')
        return redirect('active_projects')

    task = get_object_or_404(
        Task.objects.select_related('project', 'created_by'),
        pk=task_id,
        project=project,
    )

    context = {
        'project': project,
        'task': task,
        'is_project_manager': ProjectAssignment.objects.filter(
            project=project,
            user=request.user,
            role='manager',
        ).exists()
    }

    return render(request, 'projects/task_details.html', context)
