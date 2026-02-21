from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm

from .models import StudentProfile

User = get_user_model()

INPUT_CLASS = "w-full px-4 py-3 border-2 border-slate-200 dark:border-slate-600 rounded-xl bg-white dark:bg-slate-800 text-slate-900 dark:text-slate-100 focus:ring-2 focus:ring-green-300 focus:border-green-500 dark:focus:ring-green-600 dark:focus:border-green-500 transition-colors"


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "class": INPUT_CLASS,
                "placeholder": "Username",
                "autofocus": True,
            }
        )
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "class": INPUT_CLASS,
                "placeholder": "Password",
            }
        )
    )


class SignUpForm(UserCreationForm):
    role = forms.ChoiceField(
        choices=User.Role.choices,
        initial=User.Role.STUDENT,
        widget=forms.Select(attrs={"class": "w-full px-3 py-2 border border-slate-300 rounded-lg focus:ring-2 focus:ring-primary focus:border-primary"}),
    )

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "role", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if hasattr(field, "widget") and hasattr(field.widget, "attrs"):
                field.widget.attrs.setdefault("class", INPUT_CLASS)


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if hasattr(field, "widget") and hasattr(field.widget, "attrs"):
                field.widget.attrs.setdefault("class", INPUT_CLASS)


class StudentSuperheroForm(forms.ModelForm):
    """Let students choose their superhero character and give it a name (e.g. Batman)."""

    class Meta:
        model = StudentProfile
        fields = ("superhero", "superhero_custom_name")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["superhero"].widget = forms.RadioSelect(choices=StudentProfile.SUPERHERO_CHOICES)
        self.fields["superhero"].widget.attrs.setdefault("class", "sr-only peer")
        self.fields["superhero_custom_name"].required = False
        self.fields["superhero_custom_name"].widget.attrs.setdefault("placeholder", "e.g. Batman, Superman")
        self.fields["superhero_custom_name"].widget.attrs.setdefault("maxlength", "50")
        if hasattr(self.fields["superhero_custom_name"].widget, "attrs"):
            self.fields["superhero_custom_name"].widget.attrs.setdefault("class", INPUT_CLASS)


class MindGrowPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if hasattr(field, "widget") and hasattr(field.widget, "attrs"):
                field.widget.attrs.setdefault("class", INPUT_CLASS)
