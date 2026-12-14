from django.urls import path

from . import views

app_name = "contact"

urlpatterns = [
    path("", views.ContactView.as_view(), name="form"),
    path("merci/", views.ThanksView.as_view(), name="merci"),
]
