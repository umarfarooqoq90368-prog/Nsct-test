from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.contrib.auth import logout
from .models import User
from .serializers import UserRegisterSerializer, UserLoginSerializer, UserProfileSerializer

class UserViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]

    @action(methods=["post"], detail=False)
    def register(self, request):
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            user = serializer.save()
            return Response({
                "success": True,
                "user": {
                    "id": user.id,
                    "full_name": user.get_full_name(),
                    "email": user.email,
                    "student_id": user.student_id,
                    "role": user.role
                },
                "message": "Registration successful. Your Student ID is: " + user.student_id
            })

    @action(methods=["post"], detail=False)
    def login(self, request):
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid(raise_exception=True):
            user = serializer.validated_data["user"]
            return Response({
                "success": True,
                "user": {
                    "id": user.id,
                    "full_name": user.get_full_name(),
                    "email": user.email,
                    "student_id": user.student_id,
                    "role": user.role
                },
                "message": "Login successful"
            })

    @action(methods=["post"], detail=False)
    def logout(self, request):
        logout(request)
        return Response({
            "success": True,
            "message": "Logout successful"
        })

    @action(methods=["get"], detail=False, permission_classes=[IsAuthenticated])
    def profile(self, request):
        serializer = UserProfileSerializer(request.user)
        return Response({
            "success": True,
            "user": serializer.data
        })
