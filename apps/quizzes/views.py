from decimal import Decimal
from django.db import transaction
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsTeacherOrAdmin
from .models import AnswerOption, Question, Quiz, QuizAnswer, QuizAttempt
from .serializers import (
    QuestionTeacherSerializer,
    QuizAttemptSerializer,
    QuizSerializer,
    QuizSubmitSerializer,
)


class QuizViewSet(viewsets.ModelViewSet):
    serializer_class = QuizSerializer
    permission_classes = [IsTeacherOrAdmin]
    filterset_fields = ["course", "lesson", "is_published"]
    search_fields = ["title", "description"]

    def get_queryset(self):
        qs = Quiz.objects.select_related("course", "lesson").prefetch_related("questions__options")
        user = self.request.user
        if user.is_authenticated and (user.is_admin or user.is_teacher):
            return qs
        return qs.filter(is_published=True, course__is_published=True)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    @transaction.atomic
    def submit(self, request, pk=None):
        quiz = self.get_object()
        serializer = QuizSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        questions_by_id = {q.id: q for q in quiz.questions.prefetch_related("options").all()}
        if not questions_by_id:
            return Response({"detail": "This quiz has no questions yet."}, status=status.HTTP_400_BAD_REQUEST)

        points_possible = sum(q.points for q in questions_by_id.values())
        points_earned = 0
        seen_questions: set[int] = set()
        answer_records: list[tuple[Question, AnswerOption, bool]] = []

        for item in serializer.validated_data["answers"]:
            question = questions_by_id.get(item["question_id"])
            if not question:
                return Response(
                    {"detail": f"Question {item['question_id']} does not belong to this quiz."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if question.id in seen_questions:
                continue
            seen_questions.add(question.id)

            option = next((opt for opt in question.options.all() if opt.id == item["option_id"]), None)
            if not option:
                return Response(
                    {"detail": f"Option {item['option_id']} does not belong to question {question.id}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if option.is_correct:
                points_earned += question.points
            answer_records.append((question, option, option.is_correct))

        score_percent = (
            (Decimal(points_earned) / Decimal(points_possible) * Decimal("100")).quantize(Decimal("0.01"))
            if points_possible > 0
            else Decimal("0.00")
        )
        passed = score_percent >= Decimal(quiz.passing_score)

        attempt = QuizAttempt.objects.create(
            quiz=quiz,
            student=request.user,
            score_percent=score_percent,
            points_earned=points_earned,
            points_possible=points_possible,
            passed=passed,
        )
        QuizAnswer.objects.bulk_create(
            [
                QuizAnswer(
                    attempt=attempt,
                    question=question,
                    selected_option=option,
                    is_correct=is_correct,
                )
                for question, option, is_correct in answer_records
            ]
        )

        return Response(QuizAttemptSerializer(attempt).data, status=status.HTTP_201_CREATED)


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.select_related("quiz").prefetch_related("options")
    serializer_class = QuestionTeacherSerializer
    permission_classes = [IsTeacherOrAdmin]
    filterset_fields = ["quiz"]


class QuizAttemptViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = QuizAttemptSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["quiz", "passed"]

    def get_queryset(self):
        user = self.request.user
        qs = QuizAttempt.objects.select_related("quiz", "student").prefetch_related(
            "answers__question",
            "answers__selected_option",
        )
        if user.is_admin or user.is_teacher:
            return qs
        if user.is_parent:
            child_ids = user.child_links.values_list("child_id", flat=True)
            return qs.filter(student_id__in=child_ids)
        return qs.filter(student=user)
