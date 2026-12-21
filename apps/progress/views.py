from django.db.models import Avg, Sum
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.models import User
from apps.accounts.permissions import IsParentOrAdmin, IsStudentOwnerParentOrTeacher
from apps.courses.models import Enrollment
from apps.quizzes.models import QuizAttempt
from .models import AchievementBadge, EarnedBadge, LessonProgress, ParentFeedback
from .serializers import (
    AchievementBadgeSerializer,
    EarnedBadgeSerializer,
    LessonProgressSerializer,
    ParentFeedbackSerializer,
)


class LessonProgressViewSet(viewsets.ModelViewSet):
    serializer_class = LessonProgressSerializer
    permission_classes = [permissions.IsAuthenticated, IsStudentOwnerParentOrTeacher]
    filterset_fields = ["lesson", "status"]

    def get_queryset(self):
        user = self.request.user
        qs = LessonProgress.objects.select_related("student", "lesson", "lesson__course")
        if user.is_admin or user.is_teacher:
            return qs
        if user.is_parent:
            child_ids = user.child_links.values_list("child_id", flat=True)
            return qs.filter(student_id__in=child_ids)
        return qs.filter(student=user)

    def perform_create(self, serializer):
        completed_at = timezone.now() if serializer.validated_data.get("status") == LessonProgress.Status.COMPLETED else None
        serializer.save(student=self.request.user, completed_at=completed_at)

    def perform_update(self, serializer):
        new_status = serializer.validated_data.get("status")
        if new_status == LessonProgress.Status.COMPLETED and not serializer.instance.completed_at:
            serializer.save(completed_at=timezone.now())
        else:
            serializer.save()


class AchievementBadgeViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AchievementBadge.objects.all()
    serializer_class = AchievementBadgeSerializer
    permission_classes = [permissions.IsAuthenticated]


class EarnedBadgeViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = EarnedBadgeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = EarnedBadge.objects.select_related("student", "badge")
        if user.is_admin or user.is_teacher:
            return qs
        if user.is_parent:
            child_ids = user.child_links.values_list("child_id", flat=True)
            return qs.filter(student_id__in=child_ids)
        return qs.filter(student=user)


class ParentFeedbackViewSet(viewsets.ModelViewSet):
    serializer_class = ParentFeedbackSerializer
    permission_classes = [IsParentOrAdmin]

    def get_queryset(self):
        user = self.request.user
        qs = ParentFeedback.objects.select_related("parent", "student")
        if user.is_admin:
            return qs
        return qs.filter(parent=user)

    def perform_create(self, serializer):
        serializer.save(parent=self.request.user)


class ProgressSummaryView(APIView):
    """Returns aggregated progress metrics for the authenticated student or a parent's child."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        student_id = request.query_params.get("student_id")

        if student_id:
            try:
                target = User.objects.get(pk=student_id)
            except User.DoesNotExist:
                return Response({"detail": "Student not found."}, status=status.HTTP_404_NOT_FOUND)
            if not (
                user.is_admin
                or user.is_teacher
                or target == user
                or (user.is_parent and user.child_links.filter(child=target).exists())
            ):
                return Response({"detail": "Not permitted to view this student's summary."}, status=status.HTTP_403_FORBIDDEN)
        else:
            target = user

        progress_qs = LessonProgress.objects.filter(student=target)
        quiz_qs = QuizAttempt.objects.filter(student=target)
        badge_qs = EarnedBadge.objects.filter(student=target).select_related("badge")

        total_points = badge_qs.aggregate(total=Sum("badge__points_reward"))["total"] or 0
        avg_score = quiz_qs.aggregate(avg=Avg("score_percent"))["avg"]

        return Response(
            {
                "student_id": target.id,
                "student_name": target.get_full_name(),
                "enrolled_courses": Enrollment.objects.filter(student=target).count(),
                "lessons_completed": progress_qs.filter(status=LessonProgress.Status.COMPLETED).count(),
                "time_spent_minutes": progress_qs.aggregate(total=Sum("time_spent_minutes"))["total"] or 0,
                "quiz_attempts": quiz_qs.count(),
                "average_quiz_score": round(float(avg_score), 2) if avg_score is not None else 0.0,
                "badges_earned": badge_qs.count(),
                "total_points": total_points,
            }
        )
