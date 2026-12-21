from django.contrib import admin
from .models import AnswerOption, Question, Quiz, QuizAnswer, QuizAttempt


class AnswerOptionInline(admin.TabularInline):
    model = AnswerOption
    extra = 4


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ["title", "course", "passing_score", "time_limit_minutes", "is_published"]
    list_filter = ["course", "is_published"]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["prompt", "quiz", "order", "points"]
    list_filter = ["quiz"]
    inlines = [AnswerOptionInline]


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ["student", "quiz", "score_percent", "passed", "submitted_at"]
    list_filter = ["passed", "quiz"]


admin.site.register(QuizAnswer)
