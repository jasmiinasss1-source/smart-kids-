from rest_framework import serializers
from .models import Course, Enrollment, Lesson, Subject


class SubjectSerializer(serializers.ModelSerializer):
    course_count = serializers.IntegerField(source="courses.count", read_only=True)

    class Meta:
        model = Subject
        fields = ["id", "name", "slug", "description", "course_count", "created_at"]
        read_only_fields = ["id", "created_at"]


class LessonSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = [
            "id",
            "course",
            "title",
            "order",
            "content",
            "video_url",
            "duration_minutes",
            "is_published",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class CourseListSerializer(serializers.ModelSerializer):
    subject_name = serializers.CharField(source="subject.name", read_only=True)
    instructor_name = serializers.CharField(source="instructor.get_full_name", read_only=True)
    lesson_count = serializers.IntegerField(source="lessons.count", read_only=True)

    class Meta:
        model = Course
        fields = [
            "id",
            "subject",
            "subject_name",
            "instructor",
            "instructor_name",
            "title",
            "slug",
            "summary",
            "age_min",
            "age_max",
            "difficulty",
            "cover_image_url",
            "is_published",
            "lesson_count",
            "created_at",
        ]
        read_only_fields = ["id", "instructor", "created_at"]


class CourseDetailSerializer(CourseListSerializer):
    lessons = LessonSerializer(many=True, read_only=True)

    class Meta(CourseListSerializer.Meta):
        fields = CourseListSerializer.Meta.fields + ["lessons", "updated_at"]


class EnrollmentSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(source="course.title", read_only=True)
    student_email = serializers.CharField(source="student.email", read_only=True)

    class Meta:
        model = Enrollment
        fields = ["id", "student", "student_email", "course", "course_title", "enrolled_at"]
        read_only_fields = ["id", "student", "enrolled_at"]
