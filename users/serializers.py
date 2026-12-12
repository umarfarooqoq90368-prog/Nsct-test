from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User

class UserRegisterSerializer(serializers.Serializer):
    full_name = serializers.CharField(max_length=100, required=False)
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(write_only=True, min_length=8)
    confirm_password = serializers.CharField(write_only=True, min_length=8)
    username = serializers.CharField(max_length=150)
    university = serializers.CharField(max_length=200)
    department = serializers.CharField(max_length=100)
    degree_program = serializers.CharField(max_length=100)
    current_semester = serializers.IntegerField(min_value=1, max_value=10, required=False, default=1)
    graduation_year = serializers.IntegerField(min_value=2020, max_value=2035, required=False)

    def validate(self, data):
        if data["password"] != data["confirm_password"]:
            raise serializers.ValidationError("Passwords do not match")
        if User.objects.filter(username=data["username"]).exists():
            raise serializers.ValidationError("Username already exists")
        if User.objects.filter(email=data["email"]).exists():
            raise serializers.ValidationError("Email already exists")
        return data

    def save(self):
        name_parts = self.validated_data["full_name"].split() if self.validated_data.get("full_name") else []
        user = User.objects.create_user(
            self.validated_data["username"],
            email=self.validated_data["email"],
            password=self.validated_data["password"],
            university=self.validated_data["university"],
            department=self.validated_data["department"],
            degree_program=self.validated_data["degree_program"],
            current_semester=self.validated_data.get("current_semester", 1),
        )
        user.role = "student"
        if len(name_parts) >= 2:
            user.first_name = name_parts[0]
            user.last_name = " ".join(name_parts[1:])
        elif len(name_parts) == 1:
            user.first_name = name_parts[0]
        user.save()
        return user

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    password = serializers.CharField(min_length=8)

    def validate(self, data):
        user = authenticate(email=data["email"], password=data["password"])
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        self.user = user
        return data

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id", "full_name", "email", "student_id",
            "university", "department", "degree_program",
            "current_semester", "graduation_year", "role",
            "profile_image", "created_at", "updated_at"
        ]
