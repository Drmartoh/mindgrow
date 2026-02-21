from django.urls import path
from django_ratelimit.decorators import ratelimit

from . import views

app_name = "core"

# Rate limit login to reduce brute-force risk (5 per minute per IP)
login_view = ratelimit(key="ip", rate="5/m", method="POST")(views.MindGrowLoginView.as_view())

urlpatterns = [
    path("", login_view, name="home"),
    path("login/", login_view, name="login"),
    path("logout/", views.MindGrowLogoutView.as_view(), name="logout"),
    path("signup/", views.SignUpView.as_view(), name="signup"),
    path("dashboard/", views.dashboard_redirect, name="dashboard_redirect"),
    # Student
    path("dashboard/student/", views.StudentDashboardView.as_view(), name="student_dashboard"),
    # Parent
    path("dashboard/parent/", views.ParentDashboardView.as_view(), name="parent_dashboard"),
    path("dashboard/parent/link/", views.ParentLinkChildView.as_view(), name="parent_link_child"),
    path("dashboard/parent/child/<int:student_id>/progress/", views.ParentChildProgressView.as_view(), name="parent_child_progress"),
    # Teacher
    path("dashboard/teacher/", views.TeacherDashboardView.as_view(), name="teacher_dashboard"),
    path("dashboard/teacher/class/create/", views.ClassCreateView.as_view(), name="class_create"),
    path("dashboard/teacher/class/<int:class_id>/", views.ClassDetailView.as_view(), name="class_detail"),
    path("dashboard/teacher/class/<int:class_id>/add-student/", views.ClassAddStudentView.as_view(), name="class_add_student"),
    path("dashboard/teacher/student/<int:student_id>/progress/", views.TeacherStudentProgressView.as_view(), name="teacher_student_progress"),
    # School Admin
    path("dashboard/school/", views.SchoolDashboardView.as_view(), name="school_dashboard"),
    # Platform Admin
    path("dashboard/platform/", views.PlatformDashboardView.as_view(), name="platform_dashboard"),
    # Settings
    path("settings/", views.SettingsView.as_view(), name="settings"),
    path("settings/password/", views.MindGrowPasswordChangeView.as_view(), name="password_change"),
]
