from django.contrib import admin

from .models import Membership, MembershipType


@admin.register(MembershipType)
class MembershipTypeAdmin(admin.ModelAdmin):
    list_display = ("name", "duration_days", "visit_limit", "price", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "description")


@admin.register(Membership)
class MembershipAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "membership_type",
        "start_date",
        "end_date",
        "visits_left",
        "status",
    )
    list_filter = ("status", "membership_type", "start_date", "end_date")
    search_fields = ("user__username", "user__first_name", "user__last_name")
    autocomplete_fields = ("user", "membership_type")
    readonly_fields = ("created_at",)
