import pytest
from django.urls import reverse
from apps.courses.models import Course, Subject
from apps.quizzes.models import AnswerOption, Question, Quiz


@pytest.mark.django_db
def test_quiz_hides_correct_flag_and_grades_submission(api_client, teacher_user, student_user):
    subject = Subject.objects.create(name="Logic", slug="logic")
    course = Course.objects.create(
        subject=subject,
        instructor=teacher_user,
        title="Patterns",
        slug="patterns",
        summary="Spot patterns.",
        is_published=True,
    )
    quiz = Quiz.objects.create(course=course, title="Pattern Quiz", passing_score=100, is_published=True)
    question = Question.objects.create(quiz=quiz, prompt="2, 4, 6, ?", order=1, points=2)
    wrong = AnswerOption.objects.create(question=question, text="7", is_correct=False)
    right = AnswerOption.objects.create(question=question, text="8", is_correct=True)

    api_client.force_authenticate(user=student_user)
    detail = api_client.get(reverse("quiz-detail", kwargs={"pk": quiz.id}))
    assert detail.status_code == 200
    assert "is_correct" not in detail.data["questions"][0]["options"][0]

    submit = api_client.post(
        reverse("quiz-submit", kwargs={"pk": quiz.id}),
        {"answers": [{"question_id": question.id, "option_id": right.id}]},
        format="json",
    )
    assert submit.status_code == 201
    assert float(submit.data["score_percent"]) == 100.0
    assert submit.data["passed"] is True

    fail_submit = api_client.post(
        reverse("quiz-submit", kwargs={"pk": quiz.id}),
        {"answers": [{"question_id": question.id, "option_id": wrong.id}]},
        format="json",
    )
    assert fail_submit.status_code == 201
    assert fail_submit.data["passed"] is False
