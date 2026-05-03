import pytest
from django.contrib.auth.models import User
from django.urls import reverse

from submissions.models import Comment, Project, ProjectAssignment, Task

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
        assert assigned_project in response.context["active_projects"]
        assert unassigned_project not in response.context["active_projects"]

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
        assert assigned_project in response.context["active_projects"]
        assert unassigned_project not in response.context["active_projects"]
    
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
        project_from_context = response.context['active_projects'][0]
        manager_users = [
            assignment.user
            for assignment in project_from_context.manager_assignments
        ]

        assert response.status_code == 200
        assert assigned_project in response.context["active_projects"]
        assert manager in manager_users

    def test_users_can_see_their_completed_projects_separately(self, logged_in, user, manager):
        active_project = Project.objects.create(
            title="Active Project",
            description="A project still in progress.",
            created_by=manager,
        )
        completed_project = Project.objects.create(
            title="Completed Project",
            description="A project that has been completed.",
            created_by=manager,
            status="completed",
            is_completed=True,
        )
        ProjectAssignment.objects.create(
            project=active_project,
            user=user,
            role="user",
            assigned_by=manager,
        )
        ProjectAssignment.objects.create(
            project=completed_project,
            user=user,
            role="user",
            assigned_by=manager,
        )

        response = logged_in.get(reverse("active_projects"))

        assert response.status_code == 200
        assert active_project in response.context["active_projects"]
        assert active_project not in response.context["completed_projects"]
        assert completed_project in response.context["completed_projects"]
        assert completed_project not in response.context["active_projects"]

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

    def test_project_manager_can_assign_user_to_project(self, manager_client, manager):
        member = User.objects.create_user(username="member", password="password123")
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )

        response = manager_client.post(
            reverse("assign_project_user", args=[project.pk]),
            {
                "user_id": member.pk,
                "role": "user",
            },
        )

        assert response.status_code == 302
        assert response.url == reverse("manage_project_users", args=[project.pk])
        assert ProjectAssignment.objects.filter(
            project=project,
            user=member,
            role="user",
            assigned_by=manager,
        ).exists()

    def test_project_manager_can_promote_existing_assignment_to_manager(self, manager_client, manager):
        member = User.objects.create_user(username="member", password="password123")
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        assignment = ProjectAssignment.objects.create(
            project=project,
            user=member,
            role="user",
            assigned_by=manager,
        )

        response = manager_client.post(
            reverse("assign_project_user", args=[project.pk]),
            {
                "user_id": member.pk,
                "role": "manager",
            },
        )
        assignment.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("manage_project_users", args=[project.pk])
        assert assignment.role == "manager"
        assert assignment.assigned_by == manager

    def test_project_manager_cannot_assign_invalid_role(self, manager_client, manager):
        member = User.objects.create_user(username="member", password="password123")
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )

        response = manager_client.post(
            reverse("assign_project_user", args=[project.pk]),
            {
                "user_id": member.pk,
                "role": "admin",
            },
        )

        assert response.status_code == 302
        assert response.url == reverse("manage_project_users", args=[project.pk])
        assert ProjectAssignment.objects.filter(project=project, user=member).exists() is False

    def test_non_project_manager_cannot_assign_user_to_project(self, manager_client, manager):
        other_manager = User.objects.create_user(username="othermanager3", password="password123")
        other_manager.userprofile.role = "manager"
        other_manager.userprofile.save()
        member = User.objects.create_user(username="member", password="password123")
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

        response = manager_client.post(
            reverse("assign_project_user", args=[project.pk]),
            {
                "user_id": member.pk,
                "role": "user",
            },
        )

        assert response.status_code == 302
        assert response.url == reverse("active_projects")
        assert ProjectAssignment.objects.filter(project=project, user=member).exists() is False

    def test_project_manager_can_unassign_user_from_project(self, manager_client, manager):
        member = User.objects.create_user(username="member", password="password123")
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        assignment = ProjectAssignment.objects.create(
            project=project,
            user=member,
            role="user",
            assigned_by=manager,
        )

        response = manager_client.post(
            reverse("unassign_project_user", args=[project.pk, assignment.pk])
        )

        assert response.status_code == 302
        assert response.url == reverse("manage_project_users", args=[project.pk])
        assert ProjectAssignment.objects.filter(pk=assignment.pk).exists() is False

    def test_project_manager_cannot_unassign_user_with_incomplete_approved_tasks(self, manager_client, manager):
        member = User.objects.create_user(username="member", password="password123")
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        assignment = ProjectAssignment.objects.create(
            project=project,
            user=member,
            role="user",
            assigned_by=manager,
        )
        Task.objects.create(
            project=project,
            title="Incomplete Approved Task",
            description="This task should block removal.",
            created_by=member,
            status="approved",
            is_completed=False,
        )

        response = manager_client.post(
            reverse("unassign_project_user", args=[project.pk, assignment.pk])
        )

        assert response.status_code == 302
        assert response.url == reverse("manage_project_users", args=[project.pk])
        assert ProjectAssignment.objects.filter(pk=assignment.pk).exists()

    def test_project_manager_cannot_unassign_last_project_manager(self, manager_client, manager):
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

        response = manager_client.post(
            reverse("unassign_project_user", args=[project.pk, assignment.pk])
        )

        assert response.status_code == 302
        assert response.url == reverse("manage_project_users", args=[project.pk])
        assert ProjectAssignment.objects.filter(pk=assignment.pk).exists()

    def test_admin_can_assign_user_to_project(self, client, manager):
        admin = User.objects.create_user(username="admin", password="password123")
        admin.userprofile.role = "admin"
        admin.userprofile.save()
        member = User.objects.create_user(username="member", password="password123")
        project = Project.objects.create(
            title="Admin Managed Project",
            description="Admins can manage assignments.",
            created_by=manager,
        )
        client.force_login(admin)

        response = client.post(
            reverse("assign_project_user", args=[project.pk]),
            {
                "user_id": member.pk,
                "role": "user",
            },
        )

        assert response.status_code == 302
        assert response.url == reverse("manage_project_users", args=[project.pk])
        assert ProjectAssignment.objects.filter(
            project=project,
            user=member,
            role="user",
            assigned_by=admin,
        ).exists()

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

    def test_project_manager_can_approve_pending_task(self, manager_client, manager, user):
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Approve Me",
            description="A task awaiting approval.",
            created_by=user,
        )

        response = manager_client.post(
            reverse("submit_task_action", args=[project.pk, task.pk]),
            {"action": "approved"},
        )
        task.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert task.status == "approved"

    def test_project_manager_can_deny_pending_task(self, manager_client, manager, user):
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Deny Me",
            description="A task awaiting denial.",
            created_by=user,
        )

        response = manager_client.post(
            reverse("submit_task_action", args=[project.pk, task.pk]),
            {"action": "denied"},
        )
        task.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert task.status == "denied"

    def test_regular_project_user_cannot_approve_or_deny_task(self, logged_in, user, manager):
        project = Project.objects.create(
            title="User Project",
            description="A project assigned to a regular user.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=user,
            role="user",
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Protected Task",
            description="Regular users should not approve this.",
            created_by=user,
        )

        response = logged_in.post(
            reverse("submit_task_action", args=[project.pk, task.pk]),
            {"action": "approved"},
        )
        task.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert task.status == "pending"

    def test_unassigned_manager_cannot_approve_or_deny_task(self, manager_client, manager):
        other_manager = User.objects.create_user(username="othermanager2", password="password123")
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
        task = Task.objects.create(
            project=project,
            title="Other Manager Task",
            description="The logged-in manager should not manage this.",
            created_by=manager,
        )

        response = manager_client.post(
            reverse("submit_task_action", args=[project.pk, task.pk]),
            {"action": "denied"},
        )
        task.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert task.status == "pending"

    def test_already_reviewed_task_cannot_be_reviewed_again(self, manager_client, manager, user):
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Already Reviewed",
            description="This task already has a final status.",
            created_by=user,
            status="approved",
        )

        response = manager_client.post(
            reverse("submit_task_action", args=[project.pk, task.pk]),
            {"action": "denied"},
        )
        task.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert task.status == "approved"

    def test_invalid_task_action_does_not_change_status(self, manager_client, manager, user):
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Invalid Action Task",
            description="This task should remain pending.",
            created_by=user,
        )

        response = manager_client.post(
            reverse("submit_task_action", args=[project.pk, task.pk]),
            {"action": "maybe"},
        )
        task.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert task.status == "pending"

    def test_get_task_action_redirects_without_changing_status(self, manager_client, manager, user):
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the logged-in manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Get Request Task",
            description="GET should not approve or deny this task.",
            created_by=user,
        )

        response = manager_client.get(reverse("submit_task_action", args=[project.pk, task.pk]))
        task.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_project_details", args=[project.pk])
        assert task.status == "pending"

    def test_task_creator_can_mark_approved_task_complete(self, logged_in, user, manager):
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
            title="Complete Me",
            description="An approved task.",
            created_by=user,
            status="approved",
        )

        response = logged_in.post(reverse("mark_task_complete", args=[project.pk, task.pk]))
        task.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert task.is_completed is True

    def test_non_creator_cannot_mark_task_complete(self, manager_client, user, manager):
        project = Project.objects.create(
            title="Managed Project",
            description="A project managed by the manager.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="User Task",
            description="Only the creator should complete this.",
            created_by=user,
            status="approved",
        )

        response = manager_client.post(reverse("mark_task_complete", args=[project.pk, task.pk]))
        task.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert task.is_completed is False

    def test_creator_cannot_mark_unapproved_task_complete(self, logged_in, user, manager):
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
            title="Pending Task",
            description="Pending tasks cannot be completed.",
            created_by=user,
            status="pending",
        )

        response = logged_in.post(reverse("mark_task_complete", args=[project.pk, task.pk]))
        task.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert task.is_completed is False

    def test_project_manager_can_complete_project_when_all_approved_tasks_are_complete(self, manager_client, manager, user):
        project = Project.objects.create(
            title="Ready Project",
            description="All approved tasks are complete.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        Task.objects.create(
            project=project,
            title="Complete Approved Task",
            description="Done.",
            created_by=user,
            status="approved",
            is_completed=True,
        )
        Task.objects.create(
            project=project,
            title="Denied Task",
            description="Denied tasks should not block completion.",
            created_by=user,
            status="denied",
        )

        response = manager_client.post(reverse("mark_project_complete", args=[project.pk]))
        project.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("active_projects")
        assert project.is_completed is True
        assert project.status == "completed"

    def test_project_manager_cannot_complete_project_with_incomplete_approved_tasks(self, manager_client, manager, user):
        project = Project.objects.create(
            title="Blocked Project",
            description="Has incomplete approved work.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        Task.objects.create(
            project=project,
            title="Incomplete Approved Task",
            description="Not done.",
            created_by=user,
            status="approved",
            is_completed=False,
        )

        response = manager_client.post(reverse("mark_project_complete", args=[project.pk]))
        project.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_project_details", args=[project.pk])
        assert project.is_completed is False
        assert project.status == "active"

    def test_project_manager_cannot_complete_project_without_approved_tasks(self, manager_client, manager, user):
        project = Project.objects.create(
            title="No Approved Tasks Project",
            description="Only pending work exists.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        )
        Task.objects.create(
            project=project,
            title="Pending Task",
            description="Pending work.",
            created_by=user,
            status="pending",
        )

        response = manager_client.post(reverse("mark_project_complete", args=[project.pk]))
        project.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_project_details", args=[project.pk])
        assert project.is_completed is False
        assert project.status == "active"

    def test_regular_user_cannot_complete_project(self, logged_in, user, manager):
        project = Project.objects.create(
            title="User Blocked Project",
            description="A regular user cannot complete this.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=user,
            assigned_by=manager,
        )
        Task.objects.create(
            project=project,
            title="Complete Approved Task",
            description="Done.",
            created_by=user,
            status="approved",
            is_completed=True,
        )

        response = logged_in.post(reverse("mark_project_complete", args=[project.pk]))
        project.refresh_from_db()

        assert response.status_code == 302
        assert response.url == reverse("get_project_details", args=[project.pk])
        assert project.is_completed is False
        assert project.status == "active"

    def test_assigned_user_can_add_project_comment(self, logged_in, user, manager):
        project = Project.objects.create(
            title="Commented Project",
            description="A project with comments.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=user,
            assigned_by=manager,
        )

        response = logged_in.post(
            reverse("add_project_comment", args=[project.pk]),
            {"content": "This project looks good."},
        )

        assert response.status_code == 302
        assert response.url == reverse("get_project_details", args=[project.pk])
        assert Comment.objects.filter(
            project=project,
            task__isnull=True,
            author=user,
            content="This project looks good.",
        ).exists()

    def test_empty_project_comment_is_not_created(self, logged_in, user, manager):
        project = Project.objects.create(
            title="Commented Project",
            description="A project with comments.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=user,
            assigned_by=manager,
        )

        response = logged_in.post(
            reverse("add_project_comment", args=[project.pk]),
            {"content": "   "},
        )

        assert response.status_code == 302
        assert response.url == reverse("get_project_details", args=[project.pk])
        assert Comment.objects.count() == 0

    def test_unassigned_user_cannot_add_project_comment(self, logged_in, manager):
        project = Project.objects.create(
            title="Private Project",
            description="A project the user cannot access.",
            created_by=manager,
        )

        response = logged_in.post(
            reverse("add_project_comment", args=[project.pk]),
            {"content": "I should not be here."},
        )

        assert response.status_code == 302
        assert response.url == reverse("active_projects")
        assert Comment.objects.count() == 0

    def test_project_details_displays_project_comments(self, logged_in, user, manager):
        project = Project.objects.create(
            title="Commented Project",
            description="A project with comments.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=user,
            assigned_by=manager,
        )
        Comment.objects.create(
            project=project,
            author=manager,
            content="Project-level note.",
        )

        response = logged_in.get(reverse("get_project_details", args=[project.pk]))

        assert response.status_code == 200
        assert b"Project-level note." in response.content

    def test_assigned_user_can_add_task_comment(self, logged_in, user, manager):
        project = Project.objects.create(
            title="Commented Project",
            description="A project with comments.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=user,
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Commented Task",
            description="A task with comments.",
            created_by=user,
        )

        response = logged_in.post(
            reverse("add_task_comment", args=[project.pk, task.pk]),
            {"content": "Task-level note."},
        )

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert Comment.objects.filter(
            task=task,
            project__isnull=True,
            author=user,
            content="Task-level note.",
        ).exists()

    def test_empty_task_comment_is_not_created(self, logged_in, user, manager):
        project = Project.objects.create(
            title="Commented Project",
            description="A project with comments.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=user,
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Commented Task",
            description="A task with comments.",
            created_by=user,
        )

        response = logged_in.post(
            reverse("add_task_comment", args=[project.pk, task.pk]),
            {"content": "   "},
        )

        assert response.status_code == 302
        assert response.url == reverse("get_task_details", args=[project.pk, task.pk])
        assert Comment.objects.count() == 0

    def test_unassigned_user_cannot_add_task_comment(self, logged_in, manager):
        project = Project.objects.create(
            title="Private Project",
            description="A project the user cannot access.",
            created_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Private Task",
            description="A task the user cannot access.",
            created_by=manager,
        )

        response = logged_in.post(
            reverse("add_task_comment", args=[project.pk, task.pk]),
            {"content": "I should not be here."},
        )

        assert response.status_code == 302
        assert response.url == reverse("active_projects")
        assert Comment.objects.count() == 0

    def test_task_details_displays_task_comments(self, logged_in, user, manager):
        project = Project.objects.create(
            title="Commented Project",
            description="A project with comments.",
            created_by=manager,
        )
        ProjectAssignment.objects.create(
            project=project,
            user=user,
            assigned_by=manager,
        )
        task = Task.objects.create(
            project=project,
            title="Commented Task",
            description="A task with comments.",
            created_by=user,
        )
        Comment.objects.create(
            task=task,
            author=manager,
            content="Task detail note.",
        )

        response = logged_in.get(reverse("get_task_details", args=[project.pk, task.pk]))

        assert response.status_code == 200
        assert b"Task detail note." in response.content
