from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("photovoltaique/", views.PhotovoltaicView.as_view(), name="photovoltaique"),
    path("cv/telecharger/", views.download_cv, name="cv"),
    path("mentions-legales/", views.LegalView.as_view(page="mentions"), name="mentions"),
    path("confidentialite/", views.LegalView.as_view(page="confidentialite"), name="confidentialite"),
]
