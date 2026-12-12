from django.urls import path
from .tutor_views import tutor_query, tutor_search, chat_sessions, chat_session_save

urlpatterns = [
    path("tutor/query/", tutor_query, name="tutor_query"),
    path("tutor/search/", tutor_search, name="tutor_search"),
    path("sessions/", chat_sessions, name="chat_sessions"),
    path("sessions/save/", chat_session_save, name="chat_session_save"),
]