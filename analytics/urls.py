from django.urls import path
from .views import student_results, student_result_detail, university_analytics, generate_recommendations

urlpatterns = [
    path("student/", student_results, name="student_results"),
    path("student/<int:result_id>/", student_result_detail, name="student_result_detail"),
    path("university/", university_analytics, name="university_analytics"),
    path("recommendations/", generate_recommendations, name="generate_recommendations"),
]