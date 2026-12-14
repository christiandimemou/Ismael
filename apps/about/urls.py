from django.urls import path

from . import views

app_name = "about"

urlpatterns = [
    path("a-propos/", views.AboutView.as_view(), name="apropos"),
    path("parcours/", views.ParcoursView.as_view(), name="parcours"),
    path("competences/", views.SkillsView.as_view(), name="competences"),
]
