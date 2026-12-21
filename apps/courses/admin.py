from django.contrib import admin
from .models import Course, Enrollment, Lesson, Subject


class LessonInline(admin.TabularInline):
    model = Lesson
    extra = 1


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ["name", "slug", "created_at"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ["title", "subject", "difficulty", "age_min", "age_max", "is_published"]
    list_filter = ["subject", "difficulty", "is_published"]
    search_fields = ["title", "summary"]
    prepopulated_fields = {"slug": ("title",)}
    inlines = [LessonInline]


@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ["title", "course", "order", "duration_minutes", "is_published"]
    list_filter = ["course", "is_published"]


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ["student", "course", "enrolled_at"]
    search_fields = ["student__email", "course__title"]
