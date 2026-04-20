# submissions/admin.py

from django.contrib import admin
from django.contrib.admin import display
from submissions.models import ProjectRequest

# Register your models here.
@admin.register(ProjectRequest)
class ProjectRequestAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_by', 'get_assigned_users', 'priority', 'status', 'created_at')
    list_filter = ('status', 'priority')
    search_fields = ('title', 'description', 'created_by__username')
    readonly_fields = ('created_at', 'updated_at')

    @display(description="Assigned To")
    def get_assigned_users(self, obj):
        '''Display users assigned to this request from ProjectRequestAssignment'''
        assignments = obj.assignments.all()
        if not assignments:
            return 'Unassigned'
        return ','.join([f"{a.user.username} ({a.role})" for a in assignments])