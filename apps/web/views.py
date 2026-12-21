from django.shortcuts import render


def home_view(request):
    return render(request, "web/index.html")


def login_view(request):
    return render(request, "web/login.html")


def register_view(request):
    return render(request, "web/register.html")


def courses_view(request):
    return render(request, "web/courses.html")


def course_detail_view(request, slug: str):
    return render(request, "web/course_detail.html", {"course_slug": slug})


def quiz_take_view(request, quiz_id: int):
    return render(request, "web/quiz_take.html", {"quiz_id": quiz_id})


def dashboard_view(request):
    return render(request, "web/dashboard.html")
