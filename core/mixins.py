"""Role-based access mixins."""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404

from .models import Class, School, User


class ParentRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_parent:
            raise PermissionDenied("Parent access required.")
        return super().dispatch(request, *args, **kwargs)


class TeacherRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_teacher:
            raise PermissionDenied("Teacher access required.")
        return super().dispatch(request, *args, **kwargs)


class SchoolAdminRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_school_admin:
            raise PermissionDenied("School admin access required.")
        return super().dispatch(request, *args, **kwargs)


class PlatformAdminRequiredMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        if not request.user.is_platform_admin and not request.user.is_staff:
            raise PermissionDenied("Platform admin access required.")
        return super().dispatch(request, *args, **kwargs)


class TeacherClassMixin:
    """Ensure teacher can only access their own class."""

    def get_queryset(self):
        return Class.objects.filter(teacher=self.request.user).select_related("school")

    def get_class(self):
        return get_object_or_404(Class, pk=self.kwargs["class_id"], teacher=self.request.user)
