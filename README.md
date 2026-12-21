# SmartKids Hub — Django & DRF Platform

## 1. Project Overview
SmartKids Hub is a full-stack educational platform built with **Django 5.1**, **Django REST Framework 3.15**, **PostgreSQL 16**, and **JWT authentication**. It supports four distinct roles (`ADMIN`, `TEACHER`, `PARENT`, and `STUDENT`) with course authoring, ordered lessons, auto-graded quizzes, progress analytics, achievement badges, and server-rendered web templates wired directly to the REST API.

## 2. Features
- **Custom Email Authentication & JWT Rotation**: Registration (with role-escalation protection), login, token refresh, logout blacklisting, and profile management via `djangorestframework-simplejwt`.
- **Role-Based Access Control (RBAC)**: Granular DRF permission classes isolating admin directories, teacher authoring endpoints, parent-to-linked-child summaries, and student self-progress.
- **Course & Lesson Management**: Subjects, published/draft courses by age range and difficulty, ordered lessons with unique constraints, and one-click enrollments.
- **Auto-Graded Quizzes**: Public serializers strip `is_correct` flags while `/api/v1/quizzes/{id}/submit/` computes scores atomically inside a database transaction.
- **Progress, Badges & Feedback**: Track lesson completion, study minutes, quiz history, achievement badges, reward points, and parent encouragement notes.
- **OpenAPI / Swagger Documentation**: Interactive API docs powered by `drf-spectacular` at `/api/docs/` and `/api/redoc/`.
- **Web Frontend Templates**: Responsive HTML/CSS/JS pages (`/`, `/courses/`, `/courses/<slug>/`, `/quizzes/<id>/`, `/dashboard/`, `/login/`, `/register/`) connected to `/api/v1/*`.
- **Docker Ready**: Multi-step `Dockerfile` plus `docker-compose.yml` running PostgreSQL 16 with healthchecks and Gunicorn.

## 3. Technology Stack
- **Backend**: Python 3.12, Django 5.1.4, Django REST Framework 3.15.2
- **Auth**: SimpleJWT 5.3.1 (Bearer JWT + refresh token blacklist)
- **Database**: PostgreSQL 16 (`psycopg[binary]`), optional SQLite fallback (`USE_SQLITE=True`)
- **API Docs**: `drf-spectacular` (OpenAPI 3, Swagger UI, ReDoc)
- **Frontend**: Django Templates, Vanilla ES6 JS API client, responsive CSS
- **Static Files**: WhiteNoise 6.8.2
- **Server & Containers**: Gunicorn 23.0.0, Docker, Docker Compose
- **Testing**: `pytest` 8.3.4, `pytest-django` 4.9.0

## 4. Project Architecture
```text
SmartKids_Hub_Django_DRF/
├── config/                  # Settings (base, dev, prod), root URLs, WSGI/ASGI
├── apps/
│   ├── accounts/            # Custom User, ParentChildLink, JWT views, RBAC, seed command
│   ├── courses/             # Subject, Course, Lesson, Enrollment ViewSets
│   ├── quizzes/             # Quiz, Question, AnswerOption, QuizAttempt, grading
│   ├── progress/            # LessonProgress, Badges, ParentFeedback, summary API
│   └── web/                 # Template views connecting browser UI to DRF API
├── fixtures/                # sample_data.json fixture
├── templates/               # Base layout and page templates
├── static/                  # CSS stylesheet and JWT-aware api.js client
├── tests/                   # Pytest unit and integration tests
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── manage.py
```

## 5. Installation
Extract the archive and move into the project directory:
```bash
unzip SmartKids_Hub_Django_DRF.zip
cd SmartKids_Hub_Django_DRF
```

## 6. Virtual Environment Setup
```bash
python3 -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1
```

## 7. Dependencies Installation
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 8. PostgreSQL Configuration
Create the PostgreSQL database and role locally (or use Docker Compose below):
```bash
psql -U postgres -c "CREATE DATABASE smartkids_hub;"
psql -U postgres -c "CREATE USER smartkids_user WITH PASSWORD 'replace-with-strong-db-password';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE smartkids_hub TO smartkids_user;"
```
*(For a quick local run without PostgreSQL, set `USE_SQLITE=True` in `.env`.)*

## 9. Environment Variables
Copy `.env.example` to `.env` and update secret values:
```bash
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
```
Key variables: `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_SETTINGS_MODULE`, `DJANGO_ALLOWED_HOSTS`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, `POSTGRES_PORT`, `USE_SQLITE`, `CORS_ALLOWED_ORIGINS`.

## 10. Database Migrations
```bash
python manage.py migrate
python manage.py check
```

## 11. Superuser Creation
```bash
python manage.py createsuperuser
```

## 12. Sample Data Generation
Load demo accounts (admin, teacher, parent, student), subjects, courses, lessons, quiz, progress, and badge:
```bash
python manage.py seed_smartkids
# Or load the standalone JSON fixture:
python manage.py loaddata fixtures/sample_data.json
```
Demo accounts created by `seed_smartkids`:
- Admin: `admin@smartkidshub.example` / `AdminPass123!`
- Teacher: `teacher@smartkidshub.example` / `TeacherPass123!`
- Parent: `parent@smartkidshub.example` / `ParentPass123!`
- Student: `maya@smartkidshub.example` / `StudentPass123!`

## 13. Running the Development Server
```bash
python manage.py runserver 0.0.0.0:8000
```
Open:
- Web app: `http://localhost:8000/`
- Django Admin: `http://localhost:8000/admin/`
- Swagger UI: `http://localhost:8000/api/docs/`
- Health check: `http://localhost:8000/health/`

## 14. API Documentation
Base prefix: `/api/v1/`
- `POST /api/v1/auth/register/` — Register `STUDENT` or `PARENT`
- `POST /api/v1/auth/login/` — Obtain JWT `access` + `refresh` tokens
- `POST /api/v1/auth/refresh/` — Rotate refresh token
- `POST /api/v1/auth/logout/` — Blacklist refresh token
- `GET, PATCH /api/v1/auth/me/` — Current user profile
- `GET /api/v1/auth/users/` — Admin user directory
- `GET, POST /api/v1/auth/children/` — Parent-child links
- `GET, POST /api/v1/subjects/` — Subjects
- `GET, POST /api/v1/courses/` — Courses (public read published only)
- `POST /api/v1/courses/{slug}/enroll/` — Enroll student
- `GET, POST /api/v1/lessons/` — Ordered course lessons
- `GET /api/v1/enrollments/` — Scoped enrollments
- `GET, POST /api/v1/quizzes/` — Quizzes (answer flags stripped for students)
- `POST /api/v1/quizzes/{id}/submit/` — Atomic server-side grading
- `GET, POST /api/v1/questions/` — Teacher/Admin question authoring
- `GET /api/v1/quiz-attempts/` — Scoped attempt history
- `GET, POST, PATCH /api/v1/progress/` — Lesson progress records
- `GET /api/v1/badges/` — Achievement badge catalog
- `GET /api/v1/earned-badges/` — Earned badges
- `GET, POST /api/v1/parent-feedback/` — Parent notes
- `GET /api/v1/progress-summary/?student_id=<id>` — Aggregated dashboard metrics

Interactive OpenAPI schema: `/api/schema/`, Swagger UI: `/api/docs/`, ReDoc: `/api/redoc/`.

## 15. Running Automated Tests
```bash
USE_SQLITE=True pytest
# Or with Django's built-in test runner:
USE_SQLITE=True python manage.py test
```

## 16. Docker Instructions
```bash
cp .env.example .env
# Edit .env and set a strong DJANGO_SECRET_KEY and POSTGRES_PASSWORD
docker compose up --build -d
docker compose exec web python manage.py seed_smartkids
docker compose exec web python manage.py createsuperuser
docker compose logs -f web
```
Stop containers:
```bash
docker compose down
```
