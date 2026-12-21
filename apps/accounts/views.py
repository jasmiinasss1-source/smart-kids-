from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .models import ParentChildLink, User
from .permissions import IsAdminUserRole, IsParentOrAdmin
from .serializers import (
    CustomTokenObtainPairSerializer,
    ParentChildLinkSerializer,
    RegisterSerializer,
    UserSerializer,
)


class RegisterView(generics.CreateAPIView):
    """Public registration endpoint for students and parents."""

    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class LoginView(TokenObtainPairView):
    """Issues JWT access and refresh tokens with embedded user metadata."""

    serializer_class = CustomTokenObtainPairSerializer
    permission_classes = [permissions.AllowAny]


class RefreshView(TokenRefreshView):
    permission_classes = [permissions.AllowAny]


class LogoutView(APIView):
    """Blacklists the provided refresh token to end the session."""

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh_token = request.data.get("refresh")
        if not refresh_token:
            return Response({"detail": "Refresh token is required."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except TokenError:
            return Response({"detail": "Invalid or expired refresh token."}, status=status.HTTP_400_BAD_REQUEST)
        return Response({"detail": "Logged out successfully."}, status=status.HTTP_205_RESET_CONTENT)


class MeView(generics.RetrieveUpdateAPIView):
    """Retrieve or update the authenticated user's profile."""

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserAdminViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only user directory restricted to admins and teachers."""

    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminUserRole]
    filterset_fields = ["role", "grade_level"]
    search_fields = ["email", "first_name", "last_name"]


class ParentChildLinkViewSet(viewsets.ModelViewSet):
    """Manage parent-to-child links. Parents see only their own linked children."""

    serializer_class = ParentChildLinkSerializer
    permission_classes = [IsParentOrAdmin]

    def get_queryset(self):
        user = self.request.user
        if user.is_admin:
            return ParentChildLink.objects.select_related("parent", "child").all()
        return ParentChildLink.objects.select_related("parent", "child").filter(parent=user)

    def perform_create(self, serializer):
        serializer.save(parent=self.request.user)
