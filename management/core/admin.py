from django.contrib import admin

from .models import Employee, Team


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("employeeId", "name", "username", "user")
    search_fields = ("name", "username")


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ("teamId", "name")
    search_fields = ("name",)
