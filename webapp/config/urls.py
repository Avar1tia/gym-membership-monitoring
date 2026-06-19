from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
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

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
