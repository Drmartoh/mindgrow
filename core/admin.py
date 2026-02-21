from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import User, School, Class, ClassEnrollment, StudentGuardian, StudentProfile


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ("name", "school", "teacher", "grade_level")
    list_filter = ("school",)
    raw_id_fields = ("school", "teacher")


@admin.register(ClassEnrollment)
class ClassEnrollmentAdmin(admin.ModelAdmin):
    list_display = ("class_model", "student", "enrolled_at")
    list_filter = ("class_model__school",)
    raw_id_fields = ("class_model", "student")


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ("username", "email", "role", "school", "school_name", "is_staff", "is_active")
    list_filter = ("role", "school", "is_staff", "is_active")
    fieldsets = BaseUserAdmin.fieldsets + (
        ("MindGrow", {"fields": ("role", "school", "school_name")}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ("MindGrow", {"fields": ("role", "school", "school_name")}),
    )


@admin.register(StudentGuardian)
class StudentGuardianAdmin(admin.ModelAdmin):
    list_display = ("parent", "student", "created_at")
    list_filter = ("created_at",)
    raw_id_fields = ("parent", "student")


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "link_code", "total_points", "current_streak", "longest_streak", "questions_today", "daily_goal", "daily_goal_reached_date")
    list_filter = ("daily_goal_reached_date",)
    raw_id_fields = ("user",)
    fieldsets = (
        (None, {"fields": ("user", "link_code")}),
        ("Progress", {"fields": ("total_points", "current_streak", "longest_streak", "questions_today", "last_activity_date")}),
        ("Daily goal", {"fields": ("daily_goal", "daily_goal_reached_date")}),
    )
