from rest_framework import serializers
from .models import AchievementBadge, EarnedBadge, LessonProgress, ParentFeedback


class LessonProgressSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source="lesson.title", read_only=True)
    course_title = serializers.CharField(source="lesson.course.title", read_only=True)

    class Meta:
        model = LessonProgress
        fields = [
            "id",
            "student",
            "lesson",
            "lesson_title",
            "course_title",
            "status",
            "time_spent_minutes",
            "completed_at",
            "updated_at",
        ]
        read_only_fields = ["id", "student", "completed_at", "updated_at"]


class AchievementBadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = AchievementBadge
        fields = ["id", "code", "title", "description", "points_reward"]


class EarnedBadgeSerializer(serializers.ModelSerializer):
    badge_detail = AchievementBadgeSerializer(source="badge", read_only=True)

    class Meta:
        model = EarnedBadge
        fields = ["id", "student", "badge", "badge_detail", "earned_at"]
        read_only_fields = fields


class ParentFeedbackSerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source="parent.get_full_name", read_only=True)

    class Meta:
        model = ParentFeedback
        fields = ["id", "parent", "parent_name", "student", "note", "created_at"]
        read_only_fields = ["id", "parent", "created_at"]
