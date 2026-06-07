from django.urls import path

from . import views


app_name = "visits"

urlpatterns = [
    path("", views.visit_history, name="history"),
    path("new/", views.visit_create, name="create"),
    path("<int:pk>/edit/", views.VisitUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", views.VisitDeleteView.as_view(), name="delete"),
]
