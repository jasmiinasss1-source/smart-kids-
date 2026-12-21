from django.contrib import admin
from .models import AchievementBadge, EarnedBadge, LessonProgress, ParentFeedback

admin.site.register(LessonProgress)
admin.site.register(AchievementBadge)
admin.site.register(EarnedBadge)
admin.site.register(ParentFeedback)
