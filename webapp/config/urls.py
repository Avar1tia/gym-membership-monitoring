from django.contrib import admin
from django.urls import include, path


admin.site.site_header = "Администрирование спортивного зала"
admin.site.site_title = "Gym Monitor"
admin.site.index_title = "Управление данными"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("memberships/", include("memberships.urls")),
    path("visits/", include("visits.urls")),
    path("notifications/", include("notifications.urls")),
]
