"""
Core views: auth, dashboards for all roles (student, parent, teacher, school_admin, platform_admin).
"""
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import CreateView, DetailView, FormView, ListView, TemplateView

from .forms import LoginForm, MindGrowPasswordChangeForm, ProfileUpdateForm, SignUpForm, StudentSuperheroForm
from .mixins import ParentRequiredMixin, PlatformAdminRequiredMixin, SchoolAdminRequiredMixin, TeacherClassMixin, TeacherRequiredMixin
from .models import Class, ClassEnrollment, School, StudentGuardian, StudentProfile, User


class MindGrowLoginView(LoginView):
    template_name = "core/login.html"
    form_class = LoginForm
    redirect_authenticated_user = True


class MindGrowLogoutView(View):
    """Logout and redirect to login. Accepts both GET and POST so links work."""

    def get(self, request):
        logout(request)
        return redirect("core:login")

    def post(self, request):
        logout(request)
        return redirect("core:login")


class SignUpView(CreateView):
    model = User
    form_class = SignUpForm
    template_name = "core/signup.html"
    success_url = reverse_lazy("core:dashboard_redirect")

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        return redirect(self.success_url)


def dashboard_redirect(request):
    """Send user to role-specific dashboard."""
    if not request.user.is_authenticated:
        return redirect("core:login")
    if request.user.is_student:
        return redirect("core:student_dashboard")
    if request.user.is_parent:
        return redirect("core:parent_dashboard")
    if request.user.is_teacher:
        return redirect("core:teacher_dashboard")
    if request.user.is_school_admin:
        return redirect("core:school_dashboard")
    if request.user.is_platform_admin:
        return redirect("core:platform_dashboard")
    return redirect("core:student_dashboard")


class StudentDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboards/student_dashboard.html"
    login_url = "core:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile = getattr(self.request.user, "student_profile", None)
        if profile is None and self.request.user.is_student:
            from core.models import StudentProfile
            profile, _ = StudentProfile.objects.get_or_create(
                user=self.request.user,
                defaults={"total_points": 0, "current_streak": 0, "longest_streak": 0, "daily_goal": 5},
            )
        if profile and not getattr(profile, "link_code", None):
            profile.save()
        context["student_profile"] = profile
        from datetime import timedelta
        from django.utils import timezone
        from curriculum.models import Subject, StudentSkillProgress, QuestionAttempt
        if self.request.user.is_student and profile:
            today = timezone.now().date()
            start_of_week = today - timedelta(days=today.weekday())
            context["questions_this_week"] = QuestionAttempt.objects.filter(
                student=self.request.user,
                created_at__date__gte=start_of_week,
            ).count()
            context["goal_reached_today"] = profile.daily_goal_reached_date == today
            goal = max(1, getattr(profile, "daily_goal", 5))
            done = getattr(profile, "questions_today", 0) or 0
            context["daily_goal_percent"] = min(100, int(100 * done / goal))
            context["questions_left_for_goal"] = max(0, goal - done)
            context["almost_there"] = (
                not context["goal_reached_today"]
                and 1 <= context["questions_left_for_goal"] <= 2
            )
        else:
            context["questions_this_week"] = 0
            context["goal_reached_today"] = False
            context["daily_goal_percent"] = 0
            context["questions_left_for_goal"] = 0
            context["almost_there"] = False
        subjects = list(Subject.objects.filter(is_active=True).order_by("order", "name"))
        progress_by_subject = {}
        total_mastered = 0
        if self.request.user.is_student:
            for p in StudentSkillProgress.objects.filter(
                student=self.request.user
            ).select_related("skill", "skill__curriculum", "skill__curriculum__subject"):
                sid = p.skill.curriculum.subject_id
                if sid is None:
                    continue
                if sid not in progress_by_subject:
                    progress_by_subject[sid] = {"skills": 0, "mastered": 0}
                progress_by_subject[sid]["skills"] += 1
                if p.mastery_level >= 0.8:
                    progress_by_subject[sid]["mastered"] += 1
                    total_mastered += 1
        context["subjects"] = subjects
        context["total_mastered"] = total_mastered
        context["subjects_with_progress"] = [
            {
                "subject": s,
                "skills_done": progress_by_subject.get(s.id, {}).get("skills", 0),
                "mastered": progress_by_subject.get(s.id, {}).get("mastered", 0),
            }
            for s in subjects
        ]
        # Recommended subject for "Continue practicing": one with progress but not all mastered
        recommend = None
        for item in context["subjects_with_progress"]:
            if item["skills_done"] > 0 and item["mastered"] < item["skills_done"]:
                recommend = item["subject"]
                break
        if recommend is None and subjects:
            recommend = subjects[0]
        context["recommended_subject"] = recommend
        return context


class ParentDashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboards/parent_dashboard.html"
    login_url = "core:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["students"] = User.objects.filter(
            guardians__parent=self.request.user
        ).distinct()
        return context


class ParentLinkChildView(ParentRequiredMixin, View):
    """Parent enters student link code to link their account."""

    def post(self, request):
        code = (request.POST.get("link_code") or "").strip().upper()
        if not code:
            messages.error(request, "Please enter the link code from your child.")
            return redirect("core:parent_dashboard")
        profile = StudentProfile.objects.filter(link_code=code).first()
        if not profile:
            messages.error(request, "Invalid or unknown link code.")
            return redirect("core:parent_dashboard")
        student = profile.user
        _, created = StudentGuardian.objects.get_or_create(parent=request.user, student=student)
        if created:
            messages.success(request, f"Linked to {student.get_full_name() or student.username}.")
        else:
            messages.info(request, "Already linked to this child.")
        return redirect("core:parent_dashboard")


class ParentChildProgressView(ParentRequiredMixin, TemplateView):
    """Parent views one linked child's progress."""

    template_name = "dashboards/parent_child_progress.html"
    login_url = "core:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        student = get_object_or_404(
            User,
            pk=self.kwargs["student_id"],
            role=User.Role.STUDENT,
        )
        if not StudentGuardian.objects.filter(parent=self.request.user, student=student).exists():
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("You can only view your linked children.")
        from curriculum.models import StudentSkillProgress
        context["student"] = student
        context["progress_list"] = (
            StudentSkillProgress.objects.filter(student=student)
            .select_related("skill", "skill__curriculum", "skill__curriculum__subject")
            .order_by("skill__curriculum__subject__order", "-mastery_level", "skill__name")
        )
        progress_by_subject = {}
        for p in context["progress_list"]:
            subj = p.skill.curriculum.subject
            if subj and subj.id not in progress_by_subject:
                progress_by_subject[subj.id] = {"subject": subj, "items": []}
            if subj:
                progress_by_subject[subj.id]["items"].append(p)
        context["progress_by_subject"] = progress_by_subject
        context["progress_no_subject"] = [p for p in context["progress_list"] if not p.skill.curriculum.subject]
        return context


# ----- Teacher -----
class TeacherDashboardView(TeacherRequiredMixin, TemplateView):
    template_name = "dashboards/teacher_dashboard.html"
    login_url = "core:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["classes"] = Class.objects.filter(teacher=self.request.user).select_related("school").prefetch_related("enrollments").order_by("name")
        return context


class ClassCreateView(TeacherRequiredMixin, CreateView):
    model = Class
    fields = ("name", "grade_level")
    template_name = "dashboards/class_form.html"
    login_url = "core:login"

    def form_valid(self, form):
        school = self.request.user.school
        if not school:
            messages.error(self.request, "You must be assigned to a school to create a class. Contact your school admin.")
            return redirect("core:teacher_dashboard")
        form.instance.school = school
        form.instance.teacher = self.request.user
        messages.success(self.request, f"Class '{form.instance.name}' created.")
        return super().form_valid(form)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["school"] = self.request.user.school
        return context

    def get_success_url(self):
        return reverse_lazy("core:class_detail", kwargs={"class_id": self.object.pk})


class ClassDetailView(TeacherRequiredMixin, DetailView):
    model = Class
    template_name = "dashboards/class_detail.html"
    context_object_name = "class_obj"
    pk_url_kwarg = "class_id"
    login_url = "core:login"

    def get_queryset(self):
        return Class.objects.filter(teacher=self.request.user).select_related("school").prefetch_related("enrollments__student")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["enrollments"] = self.object.enrollments.select_related("student").order_by("student__first_name", "student__username")
        return context


class ClassAddStudentView(TeacherRequiredMixin, View):
    def post(self, request, class_id):
        cls = get_object_or_404(Class, pk=class_id, teacher=request.user)
        username = (request.POST.get("username") or "").strip()
        if not username:
            messages.error(request, "Enter a username.")
            return redirect("core:class_detail", class_id=class_id)
        student = User.objects.filter(username__iexact=username, role=User.Role.STUDENT).first()
        if not student:
            messages.error(request, f"No student found with username '{username}'.")
            return redirect("core:class_detail", class_id=class_id)
        _, created = ClassEnrollment.objects.get_or_create(class_model=cls, student=student)
        if created:
            messages.success(request, f"Added {student.get_full_name() or student.username} to the class.")
        else:
            messages.info(request, "Student is already in this class.")
        return redirect("core:class_detail", class_id=class_id)


class TeacherStudentProgressView(TeacherRequiredMixin, TemplateView):
    template_name = "dashboards/teacher_student_progress.html"
    login_url = "core:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        student = get_object_or_404(User, pk=self.kwargs["student_id"], role=User.Role.STUDENT)
        teacher_classes = Class.objects.filter(teacher=self.request.user).values_list("id", flat=True)
        if not ClassEnrollment.objects.filter(class_model_id__in=teacher_classes, student=student).exists():
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied("Student is not in your class.")
        from curriculum.models import StudentSkillProgress
        context["student"] = student
        context["progress_list"] = (
            StudentSkillProgress.objects.filter(student=student)
            .select_related("skill", "skill__curriculum", "skill__curriculum__subject")
            .order_by("skill__curriculum__subject__order", "-mastery_level", "skill__name")
        )
        progress_by_subject = {}
        for p in context["progress_list"]:
            subj = p.skill.curriculum.subject
            if subj and subj.id not in progress_by_subject:
                progress_by_subject[subj.id] = {"subject": subj, "items": []}
            if subj:
                progress_by_subject[subj.id]["items"].append(p)
        context["progress_by_subject"] = progress_by_subject
        context["progress_no_subject"] = [p for p in context["progress_list"] if not p.skill.curriculum.subject]
        return context


# ----- School Admin -----
class SchoolDashboardView(SchoolAdminRequiredMixin, TemplateView):
    template_name = "dashboards/school_dashboard.html"
    login_url = "core:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        school = self.request.user.school
        context["school"] = school
        if school:
            context["teachers"] = User.objects.filter(school=school, role=User.Role.TEACHER).order_by("username")
            context["classes"] = Class.objects.filter(school=school).select_related("teacher").order_by("name")
            student_ids = ClassEnrollment.objects.filter(class_model__school=school).values_list("student_id", flat=True).distinct()
            context["students"] = User.objects.filter(id__in=student_ids, role=User.Role.STUDENT).order_by("first_name", "username")
        else:
            context["teachers"] = []
            context["classes"] = []
            context["students"] = []
        return context


# ----- Platform Admin -----
class PlatformDashboardView(PlatformAdminRequiredMixin, TemplateView):
    template_name = "dashboards/platform_dashboard.html"
    login_url = "core:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["schools"] = School.objects.all().order_by("name")
        context["user_count"] = User.objects.count()
        context["student_count"] = User.objects.filter(role=User.Role.STUDENT).count()
        from curriculum.models import QuestionAttempt
        from subscriptions.models import Subscription
        context["attempts_count"] = QuestionAttempt.objects.count()
        context["active_subscriptions"] = Subscription.objects.filter(
            status__in=(Subscription.Status.ACTIVE, Subscription.Status.TRIAL),
        ).count()
        return context


# ----- Settings -----
class SettingsView(LoginRequiredMixin, TemplateView):
    template_name = "core/settings.html"
    login_url = "core:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["profile_form"] = ProfileUpdateForm(instance=self.request.user)
        context["password_form"] = MindGrowPasswordChangeForm(user=self.request.user)
        if self.request.user.is_student:
            from core.models import StudentProfile
            profile = getattr(self.request.user, "student_profile", None)
            if profile is None:
                profile, _ = StudentProfile.objects.get_or_create(user=self.request.user, defaults={"total_points": 0, "current_streak": 0, "longest_streak": 0, "daily_goal": 5})
            context["student_profile"] = profile
            context["superhero_form"] = StudentSuperheroForm(instance=profile)
            context["superhero_options"] = [{"value": v, "label": l.split(None, 1)[-1] if l else v, "emoji": profile.SUPERHERO_EMOJI.get(v, "🦸‍♂️")} for v, l in StudentProfile.SUPERHERO_CHOICES]
        return context

    def post(self, request, *args, **kwargs):
        if "update_profile" in request.POST:
            form = ProfileUpdateForm(request.POST, instance=request.user)
            if form.is_valid():
                form.save()
                messages.success(request, "Profile updated.")
                return redirect("core:settings")
            context = self.get_context_data()
            context["profile_form"] = form
            return self.render_to_response(context)
        if "update_superhero" in request.POST and request.user.is_student:
            profile = getattr(request.user, "student_profile", None)
            if profile:
                form = StudentSuperheroForm(request.POST, instance=profile)
                if form.is_valid():
                    form.save()
                    messages.success(request, "Your superhero character has been updated.")
                    return redirect("core:settings")
                context = self.get_context_data()
                context["superhero_form"] = form
                return self.render_to_response(context)
        return self.get(request, *args, **kwargs)


class MindGrowPasswordChangeView(LoginRequiredMixin, PasswordChangeView):
    template_name = "core/password_change.html"
    success_url = reverse_lazy("core:settings")
    login_url = "core:login"

    form_class = MindGrowPasswordChangeForm

    def form_valid(self, form):
        messages.success(self.request, "Your password has been changed.")
        return super().form_valid(form)
