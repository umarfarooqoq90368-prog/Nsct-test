from django.urls import path
from .views import UserViewSet

urlpatterns = [
    path("register/", UserViewSet.as_view({"post": "register"}), name="register"),
    path("login/", UserViewSet.as_view({"post": "login"}), name="login"),
    path("logout/", UserViewSet.as_view({"post": "logout"}), name="logout"),
    path("profile/", UserViewSet.as_view({"get": "profile"}), name="profile"),
]
