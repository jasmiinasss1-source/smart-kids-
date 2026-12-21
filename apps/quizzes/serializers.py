from rest_framework import serializers
from .models import AnswerOption, Question, Quiz, QuizAnswer, QuizAttempt


class AnswerOptionPublicSerializer(serializers.ModelSerializer):
    """Hides is_correct flag from students taking quizzes."""

    class Meta:
        model = AnswerOption
        fields = ["id", "text"]


class AnswerOptionTeacherSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnswerOption
        fields = ["id", "text", "is_correct"]


class QuestionPublicSerializer(serializers.ModelSerializer):
    options = AnswerOptionPublicSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ["id", "prompt", "order", "points", "options"]


class QuestionTeacherSerializer(serializers.ModelSerializer):
    options = AnswerOptionTeacherSerializer(many=True, read_only=True)

    class Meta:
        model = Question
        fields = ["id", "quiz", "prompt", "order", "points", "explanation", "options"]


class QuizSerializer(serializers.ModelSerializer):
    question_count = serializers.IntegerField(source="questions.count", read_only=True)
    questions = QuestionPublicSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = [
            "id",
            "course",
            "lesson",
            "title",
            "description",
            "passing_score",
            "time_limit_minutes",
            "is_published",
            "question_count",
            "questions",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class QuizSubmissionItemSerializer(serializers.Serializer):
    question_id = serializers.IntegerField()
    option_id = serializers.IntegerField()


class QuizSubmitSerializer(serializers.Serializer):
    answers = QuizSubmissionItemSerializer(many=True, allow_empty=False)


class QuizAnswerSerializer(serializers.ModelSerializer):
    question_prompt = serializers.CharField(source="question.prompt", read_only=True)
    selected_text = serializers.CharField(source="selected_option.text", read_only=True)
    explanation = serializers.CharField(source="question.explanation", read_only=True)

    class Meta:
        model = QuizAnswer
        fields = ["id", "question", "question_prompt", "selected_option", "selected_text", "is_correct", "explanation"]


class QuizAttemptSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source="quiz.title", read_only=True)
    answers = QuizAnswerSerializer(many=True, read_only=True)

    class Meta:
        model = QuizAttempt
        fields = [
            "id",
            "quiz",
            "quiz_title",
            "student",
            "score_percent",
            "points_earned",
            "points_possible",
            "passed",
            "submitted_at",
            "answers",
        ]
        read_only_fields = fields
