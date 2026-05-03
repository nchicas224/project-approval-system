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

def is_project_manager(user, project):
    project_id = project.pk if isinstance(project, Project) else project
    return ProjectAssignment.objects.filter(
        project_id=project_id,
        user=user,
        role='manager'
    ).exists()

def has_project_access(user, project):
    project_id = project.pk if isinstance(project, Project) else project
    return ProjectAssignment.objects.filter(
        project_id=project_id,
        user=user
    ).exists()

def is_admin(user):
    return user.userprofile.role == 'admin'

# Create your views here.
@login_required
def list_active_projects(request):
    # Construct queryset for Managers assigned to projects 
    manager_assignments = ProjectAssignment.objects.filter(
            role='manager'
        ).select_related('user')
    manager_prefetch = Prefetch(
        'assignments',
        queryset=manager_assignments,
        to_attr='manager_assignments',
    )
    
    if is_manager_or_admin(request.user):
        is_admin = request.user.userprofile.role == 'admin'

        if is_admin:
            active_projects = Project.objects.filter(
                status='active'
            ).prefetch_related(manager_prefetch)
            completed_projects = Project.objects.filter(
                status='completed'
            ).prefetch_related(manager_prefetch)
        else:
            active_projects = Project.objects.filter(
                assignments__user=request.user,
                assignments__role=request.user.userprofile.role,
                status='active',
            ).prefetch_related(manager_prefetch).distinct()
            completed_projects = Project.objects.filter(
                assignments__user=request.user,
                assignments__role=request.user.userprofile.role,
                status='completed',
            ).prefetch_related(manager_prefetch).distinct()
        
        context = {
            'active_projects': active_projects,
            'completed_projects': completed_projects,
            'is_manager_view': True,
        }
    else:
        active_projects = Project.objects.filter(
            assignments__user=request.user,
            status='active',
        ).prefetch_related(manager_prefetch).distinct()
        completed_projects = Project.objects.filter(
            assignments__user=request.user,
            status='completed',
        ).prefetch_related(manager_prefetch).distinct()

        context = {
            'active_projects': active_projects,
            'completed_projects': completed_projects,
            'is_manager_view': False,
        }
    
    return render(request, 'projects/project_list.html', context)

@login_required
def manage_project_users(request, project_id):
    project = get_object_or_404(Project, pk=project_id)

    if not (is_admin(request.user) or is_project_manager(request.user, project)):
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

    # Allow assigned users/managers to view their project tasks; admins can view any project task. If not, redirect.
    if not (has_project_access(request.user, project) or is_admin(request.user)):
        messages.error(request, 'You do not have permission to view this project.')
        return redirect('active_projects')
    
    tasks = project.tasks.select_related('created_by').order_by('-updated_at')

    context = {
        'project': project,
        'tasks': tasks,
        'pending_tasks': tasks.filter(status='pending'),
        'approved_tasks': tasks.filter(status='approved'),
        'denied_tasks': tasks.filter(status='denied'),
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

    if not (has_project_access(request.user, project) or is_admin(request.user)):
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

@login_required
def submit_task_action(request, project_id, task_id):

    if request.method != 'POST':
        return redirect('get_project_details', project_id=project_id)

    project = get_object_or_404(Project, pk=project_id)
    task = get_object_or_404(Task, pk=task_id, project=project)

    if not (is_admin(request.user) or is_project_manager(request.user, project)):
        messages.error(request, 'You do not have permission to manage this task.')
        return redirect('get_task_details', project_id=project.pk, task_id=task_id)
    
    if task.status != 'pending':
        messages.error(request, 'This task has already been reviewed.')
        return redirect('get_task_details', project_id=project.pk, task_id=task_id)

    action = request.POST.get('action')

    if action not in ('approved', 'denied'):
        messages.error(request, 'Invalid action.')
        return redirect('get_task_details', project_id=project.pk, task_id=task_id)
    
    task.status = action
    task.save()
    
    messages.success(request,f'"{task.title}" has been {action}.')
    return redirect('get_task_details', project_id=project.pk, task_id=task_id)


@login_required
def mark_task_complete(request, project_id, task_id):
    project = get_object_or_404(Project, pk=project_id)
    task = get_object_or_404(Task, pk=task_id, project=project)

    if request.method != 'POST':
        return redirect('get_task_details', project_id=project.pk, task_id=task.pk)

    if task.created_by != request.user:
        messages.error(request, 'Only the task creator can mark this task complete.')
        return redirect('get_task_details', project_id=project.pk, task_id=task.pk)

    if task.status != 'approved':
        messages.error(request, 'Only approved tasks can be marked complete.')
        return redirect('get_task_details', project_id=project.pk, task_id=task.pk)

    task.is_completed = True
    task.save()

    messages.success(request, f'"{task.title}" has been marked complete.')
    return redirect('get_task_details', project_id=project.pk, task_id=task.pk)


@login_required
def mark_project_complete(request, project_id):
    project = get_object_or_404(Project, pk=project_id)

    if request.method != 'POST':
        return redirect('get_project_details', project_id=project.pk)

    if not (is_admin(request.user) or is_project_manager(request.user, project)):
        messages.error(request, 'You do not have permission to complete this project.')
        return redirect('get_project_details', project_id=project.pk)

    has_approved_tasks = project.tasks.filter(status='approved').exists()

    if not has_approved_tasks:
        messages.error(request, 'A project must have at least one approved task before it can be completed.')
        return redirect('get_project_details', project_id=project.pk)

    has_incomplete_approved_tasks = project.tasks.filter(
        status='approved',
        is_completed=False,
    ).exists()

    if has_incomplete_approved_tasks:
        messages.error(request, 'All approved tasks must be completed before closing this project.')
        return redirect('get_project_details', project_id=project.pk)

    project.is_completed = True
    project.status = 'completed'
    project.save()

    messages.success(request, f'"{project.title}" has been marked complete.')
    return redirect('active_projects')
