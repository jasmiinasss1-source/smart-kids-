import pytest
from django.urls import reverse
from apps.accounts.models import User
from apps.courses.models import Course, Lesson, Subject
from apps.progress.models import LessonProgress


@pytest.mark.django_db
def test_parent_can_view_linked_child_summary_only(api_client, teacher_user, linked_family):
    parent, student = linked_family
    other_student = User.objects.create_user(
        email="other@smartkidshub.example",
        password="StrongPassword123!",
        first_name="Other",
        last_name="Kid",
        role=User.Role.STUDENT,
    )
    subject = Subject.objects.create(name="Reading", slug="reading")
    course = Course.objects.create(
        subject=subject,
        instructor=teacher_user,
        title="Story Builders",
        slug="story-builders",
        summary="Write short stories.",
        is_published=True,
    )
    lesson = Lesson.objects.create(course=course, title="Opening Lines", order=1, content="Start strong.")
    LessonProgress.objects.create(
        student=student,
        lesson=lesson,
        status=LessonProgress.Status.COMPLETED,
        time_spent_minutes=12,
    )

    api_client.force_authenticate(user=parent)
    allowed = api_client.get(reverse("progress-summary"), {"student_id": student.id})
    assert allowed.status_code == 200
    assert allowed.data["lessons_completed"] == 1

    denied = api_client.get(reverse("progress-summary"), {"student_id": other_student.id})
    assert denied.status_code == 403
