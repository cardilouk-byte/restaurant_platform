from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class RestaurantUserAdmin(UserAdmin):
    list_display = ("username", "email", "role", "phone", "is_active", "is_on_shift")
    list_filter = ("role", "is_active", "is_on_shift")
    search_fields = ("username", "email", "first_name", "last_name")
    ordering = ("username",)
    fieldsets = UserAdmin.fieldsets + (
        ("Restaurant", {"fields": ("role", "phone", "hired_at", "is_on_shift")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Restaurant", {"fields": ("role", "email", "phone")}),
    )
