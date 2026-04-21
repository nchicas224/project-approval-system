import pytest
from django.contrib.auth.models import User
from django.db import IntegrityError

from submissions.models import (
    Project,
    ProjectAssignment,
    ProjectRequest,
    ProjectRequestAssignment
)

@pytest.mark.django_db
class TestProject:
    def test_create_project_uses_expected_defaults(self):
        user = User.objects.create_user(username='manager', password='pass')

        project = Project.objects.create(
            title='Build a house',
            description='Construct a house for a customer',
            created_by=user,
        )

        assert project.title == 'Build a house'
        assert project.description == 'Construct a house for a customer'
        assert project.status == 'active'
        assert project.created_by == user
        assert project.is_completed is False
        assert project.created_by == user


    def test_project_str_returns_title(self):
        user = User.objects.create_user(username='manager', password='pass')

        project = Project.objects.create(
            title='Organize Tools',
            description='Plan out tool organization',
            created_by=user,
        )

        assert str(project) == 'Organize Tools'
    
@pytest.mark.django_db
class TestProjectRequest:
    def test_create_project_request_uses_expected_defaults(self):
        user = User.objects.create_user(username='manager', password='pass')

        project = Project.objects.create(
            title='Organize Tools',
            description='Plan out tool organization',
            created_by=user,
        )

        request = ProjectRequest.objects.create(
            title='Empty Toolsbox Cabinet',
            description='Empty out all of the tools your drawers and lay them on the ground.',
            project=project,
            created_by=user,
        )

        assert request.title == 'Empty Toolsbox Cabinet'
        assert request.description == 'Empty out all of the tools your drawers and lay them on the ground.'
        assert request.priority == 'low'
        assert request.status == 'pending'
        assert request.is_completed is False
        assert request.project == project
        assert request.created_by == user

    def test_project_request_str_includes_title_and_project_title(self):
            user = User.objects.create_user(username="user1", password="pass")
            project = Project.objects.create(
                title="Client Portal",
                description="Portal improvements",
                created_by=user,
            )

            request = ProjectRequest.objects.create(
                title="Add notifications",
                description="Users need alerts",
                created_by=user,
                project=project,
            )

            assert str(request) == "Add notifications (Client Portal)"


@pytest.mark.django_db
class TestProjectAssignment:
    def test_create_project_assignment_uses_expected_defaults(self):
        manager = User.objects.create_user(username="manager", password="pass")
        member = User.objects.create_user(username="member", password="pass")
        project = Project.objects.create(
            title="Ops Dashboard",
            description="Monitoring work",
            created_by=manager,
        )

        assignment = ProjectAssignment.objects.create(
            project=project,
            user=member,
            assigned_by=manager,
        )

        assert assignment.project == project
        assert assignment.user == member
        assert assignment.assigned_by == manager
        assert assignment.role == "user"

    def test_project_assignment_str_returns_readable_label(self):
        manager = User.objects.create_user(username="manager", password="pass")
        member = User.objects.create_user(username="member", password="pass")
        project = Project.objects.create(
            title="Ops Dashboard",
            description="Monitoring work",
            created_by=manager,
        )

        assignment = ProjectAssignment.objects.create(
            project=project,
            user=member,
            role="manager",
            assigned_by=manager,
        )

        assert str(assignment) == "member - Ops Dashboard (manager)"

    def test_project_assignment_prevents_duplicate_project_user_pairs(self):
        manager = User.objects.create_user(username="manager", password="pass")
        member = User.objects.create_user(username="member", password="pass")
        project = Project.objects.create(
            title="Ops Dashboard",
            description="Monitoring work",
            created_by=manager,
        )

        ProjectAssignment.objects.create(
            project=project,
            user=member,
            assigned_by=manager,
        )

        with pytest.raises(IntegrityError):
            ProjectAssignment.objects.create(
                project=project,
                user=member,
                assigned_by=manager,
            )


@pytest.mark.django_db
class TestProjectRequestAssignment:
    def test_create_project_request_assignment_uses_expected_defaults(self):
        manager = User.objects.create_user(username="manager", password="pass")
        member = User.objects.create_user(username="member", password="pass")
        project = Project.objects.create(
            title="Mobile App",
            description="App improvements",
            created_by=manager,
        )
        request = ProjectRequest.objects.create(
            title="Implement search",
            description="Add search to the app",
            created_by=member,
            project=project,
        )

        assignment = ProjectRequestAssignment.objects.create(
            project_request=request,
            user=member,
            assigned_by=manager,
        )

        assert assignment.project_request == request
        assert assignment.user == member
        assert assignment.assigned_by == manager
        assert assignment.role == "user"

    def test_project_request_assignment_str_returns_readable_label(self):
        manager = User.objects.create_user(username="manager", password="pass")
        member = User.objects.create_user(username="member", password="pass")
        project = Project.objects.create(
            title="Mobile App",
            description="App improvements",
            created_by=manager,
        )
        request = ProjectRequest.objects.create(
            title="Implement search",
            description="Add search to the app",
            created_by=member,
            project=project,
        )

        assignment = ProjectRequestAssignment.objects.create(
            project_request=request,
            user=member,
            role="manager",
            assigned_by=manager,
        )

        assert str(assignment) == "member - Implement search (manager)"

    def test_project_request_assignment_prevents_duplicate_request_user_pairs(self):
        manager = User.objects.create_user(username="manager", password="pass")
        member = User.objects.create_user(username="member", password="pass")
        project = Project.objects.create(
            title="Mobile App",
            description="App improvements",
            created_by=manager,
        )
        request = ProjectRequest.objects.create(
            title="Implement search",
            description="Add search to the app",
            created_by=member,
            project=project,
        )

        ProjectRequestAssignment.objects.create(
            project_request=request,
            user=member,
            assigned_by=manager,
        )

        with pytest.raises(IntegrityError):
            ProjectRequestAssignment.objects.create(
                project_request=request,
                user=member,
                assigned_by=manager,
            )