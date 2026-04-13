from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("generate/", views.generate_resume_view, name="generate_resume"),
    path("preview/", views.preview_resume, name="preview_resume"),
    path("chatbot/", views.chatbot, name="chatbot"),
]
