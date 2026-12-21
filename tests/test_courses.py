import pytest
from django.urls import reverse
from apps.courses.models import Course, Enrollment, Subject


@pytest.mark.django_db
def test_public_only_sees_published_courses(api_client, teacher_user):
    subject = Subject.objects.create(name="Math", slug="math")
    Course.objects.create(
        subject=subject,
        instructor=teacher_user,
        title="Published Course",
        slug="published-course",
        summary="Visible to all.",
        is_published=True,
    )
    Course.objects.create(
        subject=subject,
        instructor=teacher_user,
        title="Draft Course",
        slug="draft-course",
        summary="Hidden draft.",
        is_published=False,
    )
    res = api_client.get(reverse("course-list"))
    assert res.status_code == 200
    titles = [item["title"] for item in res.data["results"]]
    assert "Published Course" in titles
    assert "Draft Course" not in titles


@pytest.mark.django_db
def test_student_cannot_create_course(api_client, student_user):
    subject = Subject.objects.create(name="Science", slug="science")
    api_client.force_authenticate(user=student_user)
    res = api_client.post(
        reverse("course-list"),
        {
            "subject": subject.id,
            "title": "Unauthorized Course",
            "slug": "unauthorized-course",
            "summary": "Should fail.",
        },
        format="json",
    )
    assert res.status_code == 403


@pytest.mark.django_db
def test_student_can_enroll_in_published_course(api_client, teacher_user, student_user):
    subject = Subject.objects.create(name="Art", slug="art")
    course = Course.objects.create(
        subject=subject,
        instructor=teacher_user,
        title="Color Theory",
        slug="color-theory",
        summary="Learn primary colors.",
        is_published=True,
    )
    api_client.force_authenticate(user=student_user)
    res = api_client.post(reverse("course-enroll", kwargs={"slug": course.slug}))
    assert res.status_code == 201
    assert Enrollment.objects.filter(student=student_user, course=course).exists()
