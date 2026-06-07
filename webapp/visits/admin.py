from django.contrib import admin

from .models import Visit


@admin.register(Visit)
class VisitAdmin(admin.ModelAdmin):
    list_display = ("user", "membership", "visit_time", "short_comment")
    list_filter = ("visit_time", "membership__membership_type")
    search_fields = ("user__username", "user__first_name", "user__last_name", "comment")
    autocomplete_fields = ("user", "membership")
    date_hierarchy = "visit_time"

    @admin.display(description="Комментарий")
    def short_comment(self, obj):
        return obj.comment[:60]
