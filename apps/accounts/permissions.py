from rest_framework.permissions import BasePermission, SAFE_METHODS
from .models import User


class IsAdminUserRole(BasePermission):
    """Allow access strictly to ADMIN role or superusers."""

    def has_permission(self, request, view) -> bool:
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)


class IsTeacherOrAdmin(BasePermission):
    """Allow write access to teachers and admins; read-only for others if allowed."""

    def has_permission(self, request, view) -> bool:
        if not (request.user and request.user.is_authenticated):
            return False
        if request.method in SAFE_METHODS:
            return True
        return request.user.role in (User.Role.TEACHER, User.Role.ADMIN) or request.user.is_superuser


class IsParentOrAdmin(BasePermission):
    """Allow parents to access their linked children and admins to access all."""

    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_parent or request.user.is_admin)
        )


class IsStudentOwnerParentOrTeacher(BasePermission):
    """Object-level guard for student progress and quiz records."""

    def has_object_permission(self, request, view, obj) -> bool:
        user = request.user
        if not (user and user.is_authenticated):
            return False
        if user.is_admin or user.is_teacher:
            return True
        student = getattr(obj, "student", None) or getattr(obj, "user", None) or obj
        if student == user:
            return True
        if user.is_parent:
            return user.child_links.filter(child=student).exists()
        return False
