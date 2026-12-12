from django.urls import path
from .views import QuestionViewSet

urlpatterns = [
    path("list-by-subject/", QuestionViewSet.as_view({"get": "list_by_subject"}), name="list_by_subject"),
    path("practice-history/", QuestionViewSet.as_view({"get": "practice_history"}), name="practice_history"),
    path("generate/", QuestionViewSet.as_view({"post": "generate"}), name="generate"),
    path("admin-config/", QuestionViewSet.as_view({"get": "admin_config"}), name="admin_config"),
    path("bulk-approve/", QuestionViewSet.as_view({"post": "bulk_approve"}), name="bulk_approve"),
]