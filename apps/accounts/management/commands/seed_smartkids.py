from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import ParentChildLink, User
from apps.courses.models import Course, Enrollment, Lesson, Subject
from apps.progress.models import AchievementBadge, EarnedBadge, LessonProgress
from apps.quizzes.models import AnswerOption, Question, Quiz


class Command(BaseCommand):
    help = "Populate SmartKids Hub with sample users, subjects, courses, lessons, quizzes, and badges."

    @transaction.atomic
    def handle(self, *args, **options):
        admin_user, created = User.objects.get_or_create(
            email="admin@smartkidshub.example",
            defaults={
                "first_name": "Elena",
                "last_name": "Ramos",
                "role": User.Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin_user.set_password("AdminPass123!")
            admin_user.save()

        teacher, created = User.objects.get_or_create(
            email="teacher@smartkidshub.example",
            defaults={
                "first_name": "Marcus",
                "last_name": "Lin",
                "role": User.Role.TEACHER,
                "bio": "Elementary STEM and creative literacy educator.",
            },
        )
        if created:
            teacher.set_password("TeacherPass123!")
            teacher.save()

        parent, created = User.objects.get_or_create(
            email="parent@smartkidshub.example",
            defaults={
                "first_name": "Nadia",
                "last_name": "Patel",
                "role": User.Role.PARENT,
            },
        )
        if created:
            parent.set_password("ParentPass123!")
            parent.save()

        student, created = User.objects.get_or_create(
            email="maya@smartkidshub.example",
            defaults={
                "first_name": "Maya",
                "last_name": "Patel",
                "role": User.Role.STUDENT,
                "grade_level": "Grade 3",
            },
        )
        if created:
            student.set_password("StudentPass123!")
            student.save()

        ParentChildLink.objects.get_or_create(
            parent=parent,
            child=student,
            defaults={"relationship": "Mother"},
        )

        math_subject, _ = Subject.objects.get_or_create(
            slug="math-logic",
            defaults={
                "name": "Math & Logic",
                "description": "Hands-on arithmetic, fractions, and pattern puzzles.",
            },
        )
        science_subject, _ = Subject.objects.get_or_create(
            slug="young-science",
            defaults={
                "name": "Young Science",
                "description": "Plants, weather systems, solar system, and experiments.",
            },
        )

        math_course, _ = Course.objects.get_or_create(
            slug="fraction-explorers",
            defaults={
                "subject": math_subject,
                "instructor": teacher,
                "title": "Fraction Explorers",
                "summary": "Understand halves, quarters, and equivalent slices using visual models.",
                "age_min": 7,
                "age_max": 10,
                "difficulty": Course.Difficulty.BEGINNER,
                "is_published": True,
            },
        )

        science_course, _ = Course.objects.get_or_create(
            slug="backyard-ecosystems",
            defaults={
                "subject": science_subject,
                "instructor": teacher,
                "title": "Backyard Ecosystems",
                "summary": "Discover how sunlight, soil, pollinators, and water cycles work together.",
                "age_min": 6,
                "age_max": 11,
                "difficulty": Course.Difficulty.INTERMEDIATE,
                "is_published": True,
            },
        )

        lesson_1, _ = Lesson.objects.get_or_create(
            course=math_course,
            order=1,
            defaults={
                "title": "Equal Slices and Wholes",
                "content": "A fraction splits one whole object into equal parts. Four quarters make one whole.",
                "duration_minutes": 12,
                "is_published": True,
            },
        )
        Lesson.objects.get_or_create(
            course=math_course,
            order=2,
            defaults={
                "title": "Comparing Halves and Thirds",
                "content": "When a whole is cut into fewer equal pieces, each piece is larger.",
                "duration_minutes": 15,
                "is_published": True,
            },
        )
        Lesson.objects.get_or_create(
            course=science_course,
            order=1,
            defaults={
                "title": "How Plants Drink Water",
                "content": "Roots absorb water from soil and xylem tubes carry it up to the leaves.",
                "duration_minutes": 10,
                "is_published": True,
            },
        )

        Enrollment.objects.get_or_create(student=student, course=math_course)
        Enrollment.objects.get_or_create(student=student, course=science_course)

        quiz, _ = Quiz.objects.get_or_create(
            course=math_course,
            title="Fraction Basics Check-In",
            defaults={
                "lesson": lesson_1,
                "description": "Quick 2-question review on equal parts.",
                "passing_score": 70,
                "time_limit_minutes": 10,
                "is_published": True,
            },
        )
        if not quiz.questions.exists():
            q1 = Question.objects.create(
                quiz=quiz,
                prompt="How many quarters equal one whole pizza?",
                order=1,
                points=1,
                explanation="One whole divided into 4 equal slices has 4 quarters.",
            )
            AnswerOption.objects.bulk_create(
                [
                    AnswerOption(question=q1, text="2", is_correct=False),
                    AnswerOption(question=q1, text="3", is_correct=False),
                    AnswerOption(question=q1, text="4", is_correct=True),
                    AnswerOption(question=q1, text="5", is_correct=False),
                ]
            )
            q2 = Question.objects.create(
                quiz=quiz,
                prompt="Which fraction is larger?",
                order=2,
                points=1,
                explanation="1/2 divides the whole into 2 pieces, which are bigger than 1/4 pieces.",
            )
            AnswerOption.objects.bulk_create(
                [
                    AnswerOption(question=q2, text="1/2", is_correct=True),
                    AnswerOption(question=q2, text="1/4", is_correct=False),
                    AnswerOption(question=q2, text="1/6", is_correct=False),
                ]
            )

        LessonProgress.objects.get_or_create(
            student=student,
            lesson=lesson_1,
            defaults={"status": LessonProgress.Status.COMPLETED, "time_spent_minutes": 14},
        )

        badge, _ = AchievementBadge.objects.get_or_create(
            code="first_lesson",
            defaults={
                "title": "First Lesson Complete",
                "description": "Finished your first SmartKids Hub lesson.",
                "points_reward": 50,
            },
        )
        EarnedBadge.objects.get_or_create(student=student, badge=badge)

        self.stdout.write(self.style.SUCCESS("SmartKids Hub sample data seeded successfully."))
