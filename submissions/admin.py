# submissions/admin.py

from django.contrib import admin
from django.contrib.admin import display
from submissions.models import (
    Project,
    ProjectCreationRequest,
    ProjectAssignment,
    Task,
    TaskAssignment
)

# Register your models here.

@admin.register(ProjectCreationRequest)
class ProjectCreationRequestAdmin(admin.ModelAdmin):
    list_display = ("title", "requested_by", "status", "reviewed_by", "created_at")
    list_filter = ("status",)
    search_fields = ("title", "description", "requested_by__username")
    readonly_fields = ("created_at", "updated_at", "reviewed_at")

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "created_by", "status", "is_completed", "created_at")
    list_filter = ("status", "is_completed")
    search_fields = ("title", "description", "created_by__username")
    readonly_fields = ("created_at", "updated_at")

@admin.register(ProjectAssignment)
class ProjectAssignmentAdmin(admin.ModelAdmin):
    list_display = ("project", "user", "role", "assigned_by", "assigned_date")
    list_filter = ("role",)
    search_fields = ("project__title", "user__username", "assigned_by__username")
    readonly_fields = ("assigned_date",)

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_by', 'get_assigned_users', 'priority', 'status', 'created_at')
    list_filter = ('status', 'priority')
    search_fields = ('title', 'description', 'created_by__username')
    readonly_fields = ('created_at', 'updated_at')

    @display(description="Assigned To")
    def get_assigned_users(self, obj):
        '''Display users assigned to this request from TaskAssignment'''
        assignments = obj.assignments.all()
        if not assignments.exists():
            return 'Unassigned'
        return ','.join([f"{a.user.username} ({a.role})" for a in assignments])

@admin.register(TaskAssignment)
class TaskAssignmentAdmin(admin.ModelAdmin):
    list_display = ("task", "user", "role", "assigned_by", "assigned_date")
    list_filter = ("role",)
    search_fields = ("task__title", "user__username", "assigned_by__username")
    readonly_fields = ("assigned_date",)