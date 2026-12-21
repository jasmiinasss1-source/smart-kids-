from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.accounts.permissions import IsTeacherOrAdmin
from .models import Course, Enrollment, Lesson, Subject
from .serializers import (
    CourseDetailSerializer,
    CourseListSerializer,
    EnrollmentSerializer,
    LessonSerializer,
    SubjectSerializer,
)


class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.all()
    serializer_class = SubjectSerializer
    permission_classes = [IsTeacherOrAdmin]
    lookup_field = "slug"
    search_fields = ["name", "description"]


class CourseViewSet(viewsets.ModelViewSet):
    permission_classes = [IsTeacherOrAdmin]
    lookup_field = "slug"
    filterset_fields = ["subject", "difficulty", "is_published"]
    search_fields = ["title", "summary"]
    ordering_fields = ["title", "created_at", "age_min"]

    def get_queryset(self):
        qs = Course.objects.select_related("subject", "instructor").prefetch_related("lessons")
        user = self.request.user
        if not user.is_authenticated:
            return qs.filter(is_published=True)
        if user.is_admin or user.is_teacher:
            return qs
        return qs.filter(is_published=True)

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.AllowAny()]
        return [IsTeacherOrAdmin()]

    def get_serializer_class(self):
        if self.action == "retrieve":
            return CourseDetailSerializer
        return CourseListSerializer

    def perform_create(self, serializer):
        serializer.save(instructor=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def enroll(self, request, slug=None):
        course = self.get_object()
        enrollment, created = Enrollment.objects.get_or_create(student=request.user, course=course)
        serializer = EnrollmentSerializer(enrollment)
        return Response(serializer.data, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)


class LessonViewSet(viewsets.ModelViewSet):
    serializer_class = LessonSerializer
    permission_classes = [IsTeacherOrAdmin]
    filterset_fields = ["course", "is_published"]
    ordering_fields = ["order", "created_at"]

    def get_queryset(self):
        qs = Lesson.objects.select_related("course")
        user = self.request.user
        if user.is_authenticated and (user.is_admin or user.is_teacher):
            return qs
        return qs.filter(is_published=True, course__is_published=True)


class EnrollmentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = EnrollmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Enrollment.objects.select_related("student", "course")
        if user.is_admin or user.is_teacher:
            return qs
        if user.is_parent:
            child_ids = user.child_links.values_list("child_id", flat=True)
            return qs.filter(student_id__in=child_ids)
        return qs.filter(student=user)
