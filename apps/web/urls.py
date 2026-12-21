from django.urls import path
from . import views

urlpatterns = [
    path("", views.home_view, name="web-home"),
    path("login/", views.login_view, name="web-login"),
    path("register/", views.register_view, name="web-register"),
    path("courses/", views.courses_view, name="web-courses"),
    path("courses/<slug:slug>/", views.course_detail_view, name="web-course-detail"),
    path("quizzes/<int:quiz_id>/", views.quiz_take_view, name="web-quiz-take"),
    path("dashboard/", views.dashboard_view, name="web-dashboard"),
]
