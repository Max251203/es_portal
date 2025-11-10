from django.contrib import admin
from .models import User, PasswordResetCode, Role, Permission, RolePermission, Organization, RegistrationRequest

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("id","username","email","role","org")
    search_fields = ("username","email")

@admin.register(PasswordResetCode)
class ResetAdmin(admin.ModelAdmin):
    list_display = ("id","user","code","used","created_at")

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("id","code","name")

@admin.register(Permission)
class PermAdmin(admin.ModelAdmin):
    list_display = ("id","code","name")

@admin.register(RolePermission)
class RPAdmin(admin.ModelAdmin):
    list_display = ("role","permission")

@admin.register(Organization)
class OrgAdmin(admin.ModelAdmin):
    list_display = ("id","name","inn","region")
    search_fields = ("name","inn","region")

@admin.register(RegistrationRequest)
class RegReqAdmin(admin.ModelAdmin):
    list_display = ("id","email","last_name","first_name","status","created_at","processed_at")
    list_filter = ("status",)
    search_fields = ("email","last_name","first_name")