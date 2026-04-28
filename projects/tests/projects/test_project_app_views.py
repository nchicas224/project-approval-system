import pytest
from django.contrib.auth.models import User
from django.urls import reverse

from submissions.models import Project, ProjectAssignment, Task

@pytest.mark.django_db
class TestProjectAppViews:
    def test_managers_can_see_their_assigned_active_projects(self, manager_client, manager):
        assigned_project = Project.objects.create(
            title="Assigned Project",
            description="A project assigned to the manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=assigned_project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        unassigned_project = Project.objects.create(
            title="Unassigned Project",
            description="A project the manager should not see in their list.",
            created_by=manager,
        )

        response = manager_client.get(reverse("active_projects"))

        assert response.status_code == 200
        assert assigned_project in response.context["projects"]
        assert unassigned_project not in response.context["projects"]

    def test_users_can_see_their_assigned_projects(self, logged_in, user, manager):
        assigned_project = Project.objects.create(
            title="User Project",
            description="A project assigned to the user.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=assigned_project,
            user=user,
            role="user",
            assigned_by=manager,
        )
        unassigned_project = Project.objects.create(
            title="Other Project",
            description="A project the user should not see.",
            created_by=manager,
        )

        response = logged_in.get(reverse("active_projects"))

        assert response.status_code == 200
        assert assigned_project in response.context["projects"]
        assert unassigned_project not in response.context["projects"]
    
    def test_users_can_see_assigned_managers_on_their_assigned_projects(self, logged_in, user, manager):
        assigned_project = Project.objects.create(
            title="User Project",
            description="A project assigned to the user.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=assigned_project,
            user=user,
            role="user",
            assigned_by=manager,
        )
        ProjectAssignment.objects.create(
            project=assigned_project,
            user=manager,
            role='manager',
            assigned_by=manager
        )

        response = logged_in.get(reverse("active_projects"))
        project_from_context = response.context['projects'][0]
        manager_users = [
            assignment.user
            for assignment in project_from_context.manager_assignments
        ]

        assert response.status_code == 200
        assert assigned_project in response.context["projects"]
        assert manager in manager_users

    def test_anonymous_users_are_redirected_to_login(self, client):
        response = client.get(reverse("active_projects"))

        assert response.status_code == 302
        assert "/login" in response.url

    def test_users_cannot_view_projects_they_are_not_assigned_to(self, logged_in, manager):
        project = Project.objects.create(
            title="Private Project",
            description="A project the user is not assigned to.",
            created_by=manager,
        )

        response = logged_in.get(reverse("get_project_details", args=[project.pk]))

        assert response.status_code == 302
        assert response.url == reverse("active_projects")

    def test_unassigned_managers_cannot_view_project_details(self, manager_client, manager):
        project = Project.objects.create(
            title='Unassigned Project',
            description='A project this manager is not assigned to',
            created_by=manager
        )

        response = manager_client.get(reverse("get_project_details", args=[project.pk]))

        assert response.status_code == 302
        assert response.url == reverse("active_projects")

    def test_admins_can_view_unassigned_project_details(self, manager, client):
        admin = User.objects.create_user(
            username='admin',
            password='admin123'
        )

        admin.userprofile.role = 'admin'
        admin.userprofile.save()
        client.force_login(admin)

        project = Project.objects.create(
            title='Project to assigned',
            description='Admin should be able to view this project.',
            created_by=manager
        )

        response = client.get(reverse("get_project_details", args=[project.pk]))
        
        assert response.status_code == 200
        assert response.context['project'] == project



    def test_project_managers_can_access_manage_users_page(self, manager_client, manager):
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        assignment = ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )

        response = manager_client.get(reverse("manage_project_users", args=[project.pk]))

        assert response.status_code == 200
        assert response.context["project"] == project
        assert assignment in response.context["assignments"]

    def test_non_project_managers_cannot_access_manage_users_page(self, manager_client, manager):
        other_manager = User.objects.create_user(username="othermanager", password="password123")
        other_manager.userprofile.role = "manager"
        other_manager.userprofile.save()
        project = Project.objects.create(
            title="Other Manager Project",
            description="A project managed by someone else.",
            created_by=other_manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=other_manager,
            role="manager",
            assigned_by=other_manager,
        )

        response = manager_client.get(reverse("manage_project_users", args=[project.pk]))

        assert response.status_code == 302
        assert response.url == reverse("active_projects")

    def test_assigned_users_can_view_task_details(self, logged_in, user, manager):
        project = Project.objects.create(
            title="Assigned Project",
            description="A project assigned to the user.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=user,
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Inventory Tools",
            description="Count and organize tools.",
            created_by=user,
        )

        response = logged_in.get(reverse("get_task_details", args=[project.pk, task.pk]))

        assert response.status_code == 200
        assert response.context["project"] == project
        assert response.context["task"] == task
        assert b"Inventory Tools" in response.content

    def test_users_cannot_view_task_details_for_unassigned_projects(self, logged_in, manager):
        project = Project.objects.create(
            title="Private Project",
            description="A project the user is not assigned to.",
            created_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Private Task",
            description="This should not be visible.",
            created_by=manager,
        )

        response = logged_in.get(reverse("get_task_details", args=[project.pk, task.pk]))

        assert response.status_code == 302
        assert response.url == reverse("active_projects")
