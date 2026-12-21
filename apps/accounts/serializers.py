from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import ParentChildLink, User


class UserSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "avatar_url",
            "date_of_birth",
            "grade_level",
            "bio",
            "created_at",
        ]
        read_only_fields = ["id", "role", "created_at"]

    def get_full_name(self, obj: User) -> str:
        return obj.get_full_name()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)
    # Self-registration restricts role escalation: only PARENT or STUDENT allowed publicly.
    role = serializers.ChoiceField(choices=[User.Role.STUDENT, User.Role.PARENT], default=User.Role.STUDENT)

    class Meta:
        model = User
        fields = [
            "email",
            "first_name",
            "last_name",
            "password",
            "password_confirm",
            "role",
            "grade_level",
            "date_of_birth",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Includes user profile summary alongside access and refresh JWT tokens."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data


class ParentChildLinkSerializer(serializers.ModelSerializer):
    child_detail = UserSerializer(source="child", read_only=True)
    parent_detail = UserSerializer(source="parent", read_only=True)

    class Meta:
        model = ParentChildLink
        fields = ["id", "parent", "parent_detail", "child", "child_detail", "relationship", "created_at"]
        read_only_fields = ["id", "parent", "created_at"]

    def validate_child(self, value: User) -> User:
        if value.role != User.Role.STUDENT:
            raise serializers.ValidationError("Only STUDENT accounts can be linked as children.")
        return value
