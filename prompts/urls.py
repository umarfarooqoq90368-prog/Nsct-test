from django.urls import path
from .views import prompt_evaluate, prompt_submit

urlpatterns = [
    path("evaluate/", prompt_evaluate, name="prompt_evaluate"),
    path("submit/", prompt_submit, name="prompt_submit"),
]