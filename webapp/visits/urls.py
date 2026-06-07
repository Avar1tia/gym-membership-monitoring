from django.urls import path

from . import views


app_name = "visits"

urlpatterns = [
    path("", views.visit_history, name="history"),
]
