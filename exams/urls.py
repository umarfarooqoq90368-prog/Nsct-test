from django.urls import path
from .views import ExaminationViewSet

urlpatterns = [
    path("start/", ExaminationViewSet.as_view({"get": "start"}), name="start"),
    path("submit/", ExaminationViewSet.as_view({"post": "submit"}), name="submit"),
    path("record-answer/", ExaminationViewSet.as_view({"post": "record_answer"}), name="record_answer"),
    path("status/", ExaminationViewSet.as_view({"get": "status"}), name="status"),
]