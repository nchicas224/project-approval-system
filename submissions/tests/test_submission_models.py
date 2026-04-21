import pytest
from django.contrib.auth.models import User
from django.db import IntegrityError

from submissions.models import (
    Project,
    ProjectAssignment,
    ProjectCreationRequest,
    Task,
    TaskAssignment
)

@pytest.mark.django_db
class TestProjectCreationRequest:
    def test_create_project_creation_request_uses_expected_defaults(self):
        user = User.objects.create_user(username="requester", password="pass")

        creation_request = ProjectCreationRequest.objects.create(
            title="Build New Workshop",
            description="Request approval for a new workshop project.",
            requested_by=user,
        )

        assert creation_request.title == "Build New Workshop"
        assert creation_request.description == "Request approval for a new workshop project."
        assert creation_request.status == "pending"
        assert creation_request.requested_by == user
        assert creation_request.reviewed_by is None
        assert creation_request.reviewed_at is None
        assert creation_request.approved_project is None

    def test_project_creation_request_str_includes_title_and_status(self):
        user = User.objects.create_user(username="requester", password="pass")

        creation_request = ProjectCreationRequest.objects.create(
            title="Build New Workshop",
            description="Request approval for a new workshop project.",
            requested_by=user,
        )

        assert str(creation_request) == "Build New Workshop (pending)"

    def test_project_creation_request_can_link_to_approved_project(self):
        requester = User.objects.create_user(username="requester", password="pass")
        manager = User.objects.create_user(username="manager", password="pass")

        project = Project.objects.create(
            title="Build New Workshop",
            description="Approved workshop project.",
            created_by=manager,
        )

        creation_request = ProjectCreationRequest.objects.create(
            title="Build New Workshop",
            description="Request approval for a new workshop project.",
            requested_by=requester,
            reviewed_by=manager,
            approved_project=project,
            status="approved",
        )

        assert creation_request.approved_project == project
        assert creation_request.reviewed_by == manager
        assert creation_request.status == "approved"
        
        linked_request = ProjectCreationRequest.objects.get(approved_project=project)
        assert linked_request == creation_request

    def test_project_creation_request_one_to_one_allows_only_one_request_per_project(self):
        requester = User.objects.create_user(username="requester", password="pass")
        manager = User.objects.create_user(username="manager", password="pass")

        project = Project.objects.create(
            title="Build New Workshop",
            description="Approved workshop project.",
            created_by=manager,
        )

        ProjectCreationRequest.objects.create(
            title="Original Request",
            description="First request.",
            requested_by=requester,
            approved_project=project,
            status="approved",
        )

        with pytest.raises(IntegrityError):
            ProjectCreationRequest.objects.create(
                title="Duplicate Request",
                description="Second request pointing to the same project.",
                requested_by=requester,
                approved_project=project,
                status="approved",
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


    def test_project_str_returns_title(self):
        user = User.objects.create_user(username='manager', password='pass')

        project = Project.objects.create(
            title='Organize Tools',
            description='Plan out tool organization',
            created_by=user,
        )

        assert str(project) == 'Organize Tools'
    
@pytest.mark.django_db
class TestTask:
    def test_create_task_uses_expected_defaults(self):
        user = User.objects.create_user(username='manager', password='pass')

        project = Project.objects.create(
            title='Organize Tools',
            description='Plan out tool organization',
            created_by=user,
        )

        task = Task.objects.create(
            title='Empty Toolsbox Cabinet',
            description='Empty out all of the tools your drawers and lay them on the ground.',
            project=project,
            created_by=user,
        )

        assert task.title == 'Empty Toolsbox Cabinet'
        assert task.description == 'Empty out all of the tools your drawers and lay them on the ground.'
        assert task.priority == 'low'
        assert task.status == 'pending'
        assert task.is_completed is False
        assert task.project == project
        assert task.created_by == user

    def test_task_str_includes_title_and_project_title(self):
        user = User.objects.create_user(username="user1", password="pass")
        project = Project.objects.create(
            title="Client Portal",
            description="Portal improvements",
            created_by=user,
        )

        task = Task.objects.create(
            title="Add notifications",
            description="Users need alerts",
            created_by=user,
            project=project,
        )

        assert str(task) == "Add notifications (Client Portal)"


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
class TestTaskAssignment:
    def test_create_task_assignment_uses_expected_defaults(self):
        manager = User.objects.create_user(username="manager", password="pass")
        member = User.objects.create_user(username="member", password="pass")
        project = Project.objects.create(
            title="Mobile App",
            description="App improvements",
            created_by=manager,
        )
        task = Task.objects.create(
            title="Implement search",
            description="Add search to the app",
            created_by=member,
            project=project,
        )

        assignment = TaskAssignment.objects.create(
            task=task,
            user=member,
            assigned_by=manager,
        )

        assert assignment.task == task
        assert assignment.user == member
        assert assignment.assigned_by == manager
        assert assignment.role == "user"

    def test_task_assignment_str_returns_readable_label(self):
        manager = User.objects.create_user(username="manager", password="pass")
        member = User.objects.create_user(username="member", password="pass")
        project = Project.objects.create(
            title="Mobile App",
            description="App improvements",
            created_by=manager,
        )
        task = Task.objects.create(
            title="Implement search",
            description="Add search to the app",
            created_by=member,
            project=project,
        )

        assignment = TaskAssignment.objects.create(
            task=task,
            user=member,
            role="manager",
            assigned_by=manager,
        )

        assert str(assignment) == "member (manager) - Implement search (Mobile App)"

    def test_task_assignment_prevents_duplicate_task_user_pairs(self):
        manager = User.objects.create_user(username="manager", password="pass")
        member = User.objects.create_user(username="member", password="pass")
        project = Project.objects.create(
            title="Mobile App",
            description="App improvements",
            created_by=manager,
        )
        task = Task.objects.create(
            title="Implement search",
            description="Add search to the app",
            created_by=member,
            project=project,
        )

        TaskAssignment.objects.create(
            task=task,
            user=member,
            assigned_by=manager,
        )

        with pytest.raises(IntegrityError):
            TaskAssignment.objects.create(
                task=task,
                user=member,
                assigned_by=manager,
            )