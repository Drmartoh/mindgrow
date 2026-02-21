"""
Core models: Custom User with roles, School, Class, enrollments.
"""
import secrets
from django.contrib.auth.models import AbstractUser
from django.db import models


class School(models.Model):
    """School/organisation – linked to school_admin and teachers."""

    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True, max_length=80)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class User(AbstractUser):
    """Custom user with role-based access."""

    class Role(models.TextChoices):
        STUDENT = "student", "Student"
        PARENT = "parent", "Parent"
        TEACHER = "teacher", "Teacher"
        SCHOOL_ADMIN = "school_admin", "School Admin"
        PLATFORM_ADMIN = "platform_admin", "Platform Admin"

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT,
    )
    school = models.ForeignKey(
        School,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="members",
        help_text="For teachers and school_admin: the school they belong to.",
    )
    school_name = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    def get_role_display(self):
        return self.Role(self.role).label if self.role else ""

    @property
    def is_student(self):
        return self.role == self.Role.STUDENT

    @property
    def is_parent(self):
        return self.role == self.Role.PARENT

    @property
    def is_teacher(self):
        return self.role == self.Role.TEACHER

    @property
    def is_school_admin(self):
        return self.role == self.Role.SCHOOL_ADMIN

    @property
    def is_platform_admin(self):
        return self.role == self.Role.PLATFORM_ADMIN


class StudentGuardian(models.Model):
    """Links a parent user to one or more student users."""

    parent = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="guardian_links",
        limit_choices_to={"role": User.Role.PARENT},
    )
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="guardians",
        limit_choices_to={"role": User.Role.STUDENT},
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["parent", "student"]]

    def __str__(self):
        return f"{self.parent} → {self.student}"


class StudentProfile(models.Model):
    """Gamification and parent linking for students."""

    SUPERHERO_CHOICES = [
        ("hero", "🦸‍♂️ Super Hero"),
        ("heroine", "🦸‍♀️ Super Heroine"),
        ("villain_m", "🦹‍♂️ Dark Hero"),
        ("villain_f", "🦹‍♀️ Dark Heroine"),
        ("wizard", "🧙‍♂️ Wizard"),
        ("wizard_f", "🧙‍♀️ Witch"),
        ("astronaut", "👨‍🚀 Astronaut"),
        ("astronaut_f", "👩‍🚀 Astronaut"),
        ("ninja", "🥷 Ninja"),
        ("robot", "🤖 Robot"),
    ]
    SUPERHERO_EMOJI = {"hero": "🦸‍♂️", "heroine": "🦸‍♀️", "villain_m": "🦹‍♂️", "villain_f": "🦹‍♀️", "wizard": "🧙‍♂️", "wizard_f": "🧙‍♀️", "astronaut": "👨‍🚀", "astronaut_f": "👩‍🚀", "ninja": "🥷", "robot": "🤖"}
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="student_profile",
        limit_choices_to={"role": User.Role.STUDENT},
    )
    superhero = models.CharField(
        max_length=20,
        choices=SUPERHERO_CHOICES,
        default="hero",
        blank=True,
        help_text="Character the student chose for their profile.",
    )
    superhero_custom_name = models.CharField(
        max_length=50,
        blank=True,
        help_text="Name the student gave their hero (e.g. Batman, Superman). Used in TTS and UI.",
    )
    total_points = models.PositiveIntegerField(default=0)
    current_streak = models.PositiveIntegerField(default=0)
    longest_streak = models.PositiveIntegerField(default=0)
    questions_today = models.PositiveIntegerField(default=0)
    daily_goal = models.PositiveSmallIntegerField(
        default=5,
        help_text="Number of questions to complete each day for goal.",
    )
    last_activity_date = models.DateField(null=True, blank=True)
    daily_goal_reached_date = models.DateField(
        null=True,
        blank=True,
        help_text="Last date the student reached their daily goal (for showing celebration once per day).",
    )
    link_code = models.CharField(
        max_length=10,
        unique=True,
        blank=True,
        help_text="Code for parent to link to this student.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user} – {self.total_points} pts"

    def save(self, *args, **kwargs):
        if not self.link_code:
            self.link_code = secrets.token_hex(4).upper()[:8]
        super().save(*args, **kwargs)

    def get_superhero_emoji(self):
        return self.SUPERHERO_EMOJI.get(self.superhero or "hero", "🦸‍♂️")

    def get_superhero_name(self):
        """Display name for TTS and UI: custom name (e.g. Batman) if set, else default (e.g. Super Hero)."""
        if self.superhero_custom_name and self.superhero_custom_name.strip():
            return self.superhero_custom_name.strip()
        names = {"hero": "Super Hero", "heroine": "Super Heroine", "villain_m": "Dark Hero", "villain_f": "Dark Heroine", "wizard": "Wizard", "wizard_f": "Witch", "astronaut": "Astronaut", "astronaut_f": "Astronaut", "ninja": "Ninja", "robot": "Robot"}
        return names.get(self.superhero or "hero", "Super Hero")


class Class(models.Model):
    """A class/group – has one teacher and many students (via ClassEnrollment)."""

    name = models.CharField(max_length=100)
    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="classes",
    )
    teacher = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="teaching_classes",
        limit_choices_to={"role": User.Role.TEACHER},
    )
    grade_level = models.PositiveSmallIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["school", "name"]
        unique_together = [["school", "name"]]

    def __str__(self):
        return f"{self.name} ({self.school.name})"


class ClassEnrollment(models.Model):
    """Student enrolled in a class."""

    class_model = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name="enrollments",
    )
    student = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="class_enrollments",
        limit_choices_to={"role": User.Role.STUDENT},
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["class_model", "student"]]

    def __str__(self):
        return f"{self.student} in {self.class_model}"
