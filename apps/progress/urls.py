from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    AchievementBadgeViewSet,
    EarnedBadgeViewSet,
    LessonProgressViewSet,
    ParentFeedbackViewSet,
    ProgressSummaryView,
)

router = DefaultRouter()
router.register("progress", LessonProgressViewSet, basename="lesson-progress")
router.register("badges", AchievementBadgeViewSet, basename="badge")
router.register("earned-badges", EarnedBadgeViewSet, basename="earned-badge")
router.register("parent-feedback", ParentFeedbackViewSet, basename="parent-feedback")

urlpatterns = [
    path("progress-summary/", ProgressSummaryView.as_view(), name="progress-summary"),
    path("", include(router.urls)),
]
