import pytest
from django.contrib.auth.models import User
from django.urls import reverse

from submissions.models import (
    Project,
    ProjectAssignment,
    ProjectCreationRequest,
)


@pytest.mark.django_db
class TestProjectApprovalList:
    def test_requires_login(self, client):
        response = client.get(reverse("project_approvals_list"))

        assert response.status_code == 302
        assert "/login" in response.url

    def test_regular_user_can_access_their_project_requests(self, logged_in, user, manager):
        own_pending_request = ProjectCreationRequest.objects.create(
            title="Own Pending Project",
            description="A pending request created by the logged-in user.",
            requested_by=user,
        )
        other_pending_request = ProjectCreationRequest.objects.create(
            title="Other Pending Project",
            description="A pending request created by another user.",
            requested_by=manager,
        )

        response = logged_in.get(reverse("project_approvals_list"))

        assert response.status_code == 200
        assert own_pending_request in response.context["pending_projects"]
        assert other_pending_request not in response.context["pending_projects"]

    def test_manager_can_access_pending_project_requests(self, manager_client, user):
        pending_request = ProjectCreationRequest.objects.create(
            title="Pending Project",
            description="A pending project request.",
            requested_by=user,
        )

        response = manager_client.get(reverse("project_approvals_list"))

        assert response.status_code == 200
        assert pending_request in response.context["pending_projects"]


@pytest.mark.django_db
class TestHandleProjectApproval:
    def test_approve_creates_project_and_assignments(self, manager_client, manager, user):
        project_request = ProjectCreationRequest.objects.create(
            title="New Workshop",
            description="Request a new workshop project.",
            requested_by=user,
        )

        response = manager_client.post(
            reverse("handle_approval", args=[project_request.pk]),
            {"action": "approved"},
        )
        project_request.refresh_from_db()

        project = project_request.approved_project
        assert response.status_code == 302
        assert project_request.status == "approved"
        assert project_request.reviewed_by == manager
        assert project_request.reviewed_at is not None
        assert project.title == "New Workshop"
        assert project.description == "Request a new workshop project."
        assert project.created_by == user
        assert ProjectAssignment.objects.filter(
            project=project,
            user=manager,
            role="manager",
            assigned_by=manager,
        ).exists()
        assert ProjectAssignment.objects.filter(
            project=project,
            user=user,
            role="user",
            assigned_by=manager,
        ).exists()

    def test_deny_changes_project_request_status(self, manager_client, manager, user):
        project_request = ProjectCreationRequest.objects.create(
            title="Denied Project",
            description="A project request to deny.",
            requested_by=user,
        )

        response = manager_client.post(
            reverse("handle_approval", args=[project_request.pk]),
            {"action": "denied"},
        )
        project_request.refresh_from_db()

        assert response.status_code == 302
        assert project_request.status == "denied"
        assert project_request.reviewed_by == manager
        assert project_request.reviewed_at is not None
        assert project_request.approved_project is None
        assert Project.objects.filter(title="Denied Project").exists() is False

    def test_admin_cannot_handle_project_approval_from_this_view(self, client, user):
        admin = User.objects.create_user(username="admin", password="password123")
        admin.userprofile.role = "admin"
        admin.userprofile.save()
        client.force_login(admin)
        project_request = ProjectCreationRequest.objects.create(
            title="Admin Blocked Project",
            description="Admins should use the admin portal.",
            requested_by=user,
        )

        response = client.post(
            reverse("handle_approval", args=[project_request.pk]),
            {"action": "approved"},
        )
        project_request.refresh_from_db()

        assert response.status_code == 302
        assert project_request.status == "pending"
        assert project_request.approved_project is None

    def test_already_handled_project_request_is_not_processed_again(self, manager_client, user):
        existing_project = Project.objects.create(
            title="Existing Project",
            description="Already created.",
            created_by=user,
        )
        project_request = ProjectCreationRequest.objects.create(
            title="Existing Project",
            description="Already created.",
            requested_by=user,
            status="approved",
            approved_project=existing_project,
        )

        response = manager_client.post(
            reverse("handle_approval", args=[project_request.pk]),
            {"action": "approved"},
        )
        project_request.refresh_from_db()

        assert response.status_code == 302
        assert project_request.approved_project == existing_project
        assert Project.objects.filter(title="Existing Project").count() == 1
