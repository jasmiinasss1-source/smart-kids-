import pytest
from rest_framework.test import APIClient
from apps.accounts.models import ParentChildLink, User


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def admin_user(db):
    return User.objects.create_superuser(
        email="admin-test@smartkidshub.example",
        password="StrongPassword123!",
        first_name="Admin",
        last_name="User",
    )


@pytest.fixture
def teacher_user(db):
    return User.objects.create_user(
        email="teacher-test@smartkidshub.example",
        password="StrongPassword123!",
        first_name="Teacher",
        last_name="User",
        role=User.Role.TEACHER,
    )


@pytest.fixture
def parent_user(db):
    return User.objects.create_user(
        email="parent-test@smartkidshub.example",
        password="StrongPassword123!",
        first_name="Parent",
        last_name="User",
        role=User.Role.PARENT,
    )


@pytest.fixture
def student_user(db):
    return User.objects.create_user(
        email="student-test@smartkidshub.example",
        password="StrongPassword123!",
        first_name="Student",
        last_name="User",
        role=User.Role.STUDENT,
        grade_level="Grade 3",
    )


@pytest.fixture
def linked_family(parent_user, student_user):
    ParentChildLink.objects.create(parent=parent_user, child=student_user, relationship="Guardian")
    return parent_user, student_user
