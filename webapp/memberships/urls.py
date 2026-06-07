from django.urls import path

from . import views


app_name = "memberships"

urlpatterns = [
    path("", views.membership_list, name="list"),
    path("new/", views.MembershipCreateView.as_view(), name="create"),
    path("<int:pk>/edit/", views.MembershipUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", views.MembershipDeleteView.as_view(), name="delete"),
    path("types/", views.MembershipTypeListView.as_view(), name="type_list"),
    path("types/new/", views.MembershipTypeCreateView.as_view(), name="type_create"),
    path(
        "types/<int:pk>/edit/",
        views.MembershipTypeUpdateView.as_view(),
        name="type_update",
    ),
    path(
        "types/<int:pk>/delete/",
        views.MembershipTypeDeleteView.as_view(),
        name="type_delete",
    ),
]
