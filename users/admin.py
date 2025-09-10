from django.contrib import admin

# Register your models here.

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import UserAccount

@admin.register(UserAccount)
class UserAccountAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("ERP Info", {"fields": ("role", "company")}),)
    list_display = ("username", "email", "role", "company", "is_staff", "is_active")
    list_filter = ("role", "company", "is_staff", "is_active")

