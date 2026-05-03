from django.http import Http404
from django.contrib.auth.models import User
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Prefetch

from approvals.views import is_manager_or_admin
from project_approval_system.analytics import log_event
from submissions.models import (
    Comment,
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
    # Prefetch only manager assignments so the project list can render "Managed by" without N+1 queries.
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
    assigned_user_ids = assignments.values_list('user_id', flat=True)
    available_users = User.objects.exclude(
        id__in=assigned_user_ids
    ).order_by('username')

    context = {
        'project': project,
        'assignments': assignments,
        'available_users': available_users,
    }

    return render(request, 'projects/manage_project_users.html', context)


@login_required
def assign_project_user(request, project_id):
    project = get_object_or_404(Project, pk=project_id)

    if not (is_admin(request.user) or is_project_manager(request.user, project)):
        messages.error(request, 'You do not have permission to manage users for this project.')
        return redirect('active_projects')

    if request.method != 'POST':
        return redirect('manage_project_users', project_id=project.pk)

    user_id = request.POST.get('user_id')
    role = request.POST.get('role', 'user')

    if role not in ('manager', 'user'):
        messages.error(request, 'Invalid project role.')
        return redirect('manage_project_users', project_id=project.pk)

    user_to_assign = get_object_or_404(User, pk=user_id)

    # get_or_create keeps assignment idempotent and lets role changes update an existing row.
    assignment, created = ProjectAssignment.objects.get_or_create(
        project=project,
        user=user_to_assign,
        defaults={
            'role': role,
            'assigned_by': request.user,
        },
    )

    if not created and assignment.role != role:
        assignment.role = role
        assignment.assigned_by = request.user
        assignment.save()

    log_event(
        'project_user_assigned',
        request.user,
        project_id=project.pk,
        assigned_user_id=user_to_assign.pk,
        assigned_username=user_to_assign.username,
        role=role,
        created=created,
    )
    messages.success(request, f'{user_to_assign.username} has been assigned to {project.title}.')
    return redirect('manage_project_users', project_id=project.pk)


@login_required
def unassign_project_user(request, project_id, assignment_id):
    project = get_object_or_404(Project, pk=project_id)
    assignment = get_object_or_404(ProjectAssignment, pk=assignment_id, project=project)

    if not (is_admin(request.user) or is_project_manager(request.user, project)):
        messages.error(request, 'You do not have permission to manage users for this project.')
        return redirect('active_projects')

    if request.method != 'POST':
        return redirect('manage_project_users', project_id=project.pk)

    # A project must always retain at least one manager assignment.
    if assignment.role == 'manager':
        manager_count = ProjectAssignment.objects.filter(
            project=project,
            role='manager',
        ).count()

        if manager_count <= 1:
            messages.error(request, 'A project must have at least one manager.')
            return redirect('manage_project_users', project_id=project.pk)

    # Prevent removing the only person who can currently complete their approved work.
    has_incomplete_approved_tasks = project.tasks.filter(
        created_by=assignment.user,
        status='approved',
        is_completed=False,
    ).exists()

    if has_incomplete_approved_tasks:
        messages.error(request, 'Users with incomplete approved tasks cannot be removed from this project.')
        return redirect('manage_project_users', project_id=project.pk)

    username = assignment.user.username
    removed_user_id = assignment.user_id
    removed_role = assignment.role
    assignment.delete()

    log_event(
        'project_user_unassigned',
        request.user,
        project_id=project.pk,
        removed_user_id=removed_user_id,
        removed_username=username,
        removed_role=removed_role,
    )
    messages.success(request, f'{username} has been removed from {project.title}.')
    return redirect('manage_project_users', project_id=project.pk)

@login_required
def get_project_details(request, project_id):
    project = get_object_or_404(Project, pk=project_id)

    # Allow assigned users/managers to view their project tasks; admins can view any project task. If not, redirect.
    if not (has_project_access(request.user, project) or is_admin(request.user)):
        messages.error(request, 'You do not have permission to view this project.')
        return redirect('active_projects')
    
    tasks = project.tasks.select_related('created_by').order_by('-updated_at')
    comments = project.comments.select_related('author').order_by('created_at')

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
        ).exists(),
        'comments': comments,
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
    comments = task.comments.select_related('author').order_by('created_at')

    context = {
        'project': project,
        'task': task,
        'is_project_manager': ProjectAssignment.objects.filter(
            project=project,
            user=request.user,
            role='manager',
        ).exists(),
        'comments': comments,
    }

    return render(request, 'projects/task_details.html', context)


@login_required
def add_project_comment(request, project_id):
    project = get_object_or_404(Project, pk=project_id)

    if not (has_project_access(request.user, project) or is_admin(request.user)):
        messages.error(request, 'You do not have permission to comment on this project.')
        return redirect('active_projects')

    if request.method != 'POST':
        return redirect('get_project_details', project_id=project.pk)

    content = request.POST.get('content', '').strip()

    if not content:
        messages.error(request, 'Comment cannot be empty.')
        return redirect('get_project_details', project_id=project.pk)

    comment = Comment.objects.create(
        project=project,
        author=request.user,
        content=content,
    )

    log_event(
        'project_comment_added',
        request.user,
        project_id=project.pk,
        comment_id=comment.pk,
    )
    messages.success(request, 'Comment added.')
    return redirect('get_project_details', project_id=project.pk)


@login_required
def add_task_comment(request, project_id, task_id):
    project = get_object_or_404(Project, pk=project_id)

    if not (has_project_access(request.user, project) or is_admin(request.user)):
        messages.error(request, 'You do not have permission to comment on this task.')
        return redirect('active_projects')

    task = get_object_or_404(Task, pk=task_id, project=project)

    if request.method != 'POST':
        return redirect('get_task_details', project_id=project.pk, task_id=task.pk)

    content = request.POST.get('content', '').strip()

    if not content:
        messages.error(request, 'Comment cannot be empty.')
        return redirect('get_task_details', project_id=project.pk, task_id=task.pk)

    comment = Comment.objects.create(
        task=task,
        author=request.user,
        content=content,
    )

    log_event(
        'task_comment_added',
        request.user,
        project_id=project.pk,
        task_id=task.pk,
        comment_id=comment.pk,
    )
    messages.success(request, 'Comment added.')
    return redirect('get_task_details', project_id=project.pk, task_id=task.pk)

@login_required
def submit_task_action(request, project_id, task_id):

    if request.method != 'POST':
        return redirect('get_project_details', project_id=project_id)

    project = get_object_or_404(Project, pk=project_id)
    task = get_object_or_404(Task, pk=task_id, project=project)

    if not (is_admin(request.user) or is_project_manager(request.user, project)):
        messages.error(request, 'You do not have permission to manage this task.')
        return redirect('get_task_details', project_id=project.pk, task_id=task_id)
    
    # Reviewed tasks are final for MVP and cannot be approved/denied again.
    if task.status != 'pending':
        messages.error(request, 'This task has already been reviewed.')
        return redirect('get_task_details', project_id=project.pk, task_id=task_id)

    action = request.POST.get('action')

    if action not in ('approved', 'denied'):
        messages.error(request, 'Invalid action.')
        return redirect('get_task_details', project_id=project.pk, task_id=task_id)
    
    task.status = action
    task.save()
    
    log_event(
        'task_reviewed',
        request.user,
        project_id=project.pk,
        task_id=task.pk,
        task_title=task.title,
        status=action,
    )
    messages.success(request,f'"{task.title}" has been {action}.')
    return redirect('get_task_details', project_id=project.pk, task_id=task_id)


@login_required
def mark_task_complete(request, project_id, task_id):
    project = get_object_or_404(Project, pk=project_id)
    task = get_object_or_404(Task, pk=task_id, project=project)

    if request.method != 'POST':
        return redirect('get_task_details', project_id=project.pk, task_id=task.pk)

    # Only the creator can mark their own approved task complete.
    if task.created_by != request.user:
        messages.error(request, 'Only the task creator can mark this task complete.')
        return redirect('get_task_details', project_id=project.pk, task_id=task.pk)

    if task.status != 'approved':
        messages.error(request, 'Only approved tasks can be marked complete.')
        return redirect('get_task_details', project_id=project.pk, task_id=task.pk)

    task.is_completed = True
    task.save()

    log_event(
        'task_completed',
        request.user,
        project_id=project.pk,
        task_id=task.pk,
        task_title=task.title,
    )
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

    # MVP completion rule: projects need approved work, and all approved work must be complete.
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

    log_event(
        'project_completed',
        request.user,
        project_id=project.pk,
        project_title=project.title,
    )
    messages.success(request, f'"{project.title}" has been marked complete.')
    return redirect('active_projects')
