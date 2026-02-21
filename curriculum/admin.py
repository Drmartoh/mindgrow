from django.contrib import admin
from .models import Subject, Curriculum, Skill, Question, AudioAsset, StudentSkillProgress, QuestionAttempt


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "icon", "order", "is_active")
    list_editable = ("order", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)


@admin.register(Curriculum)
class CurriculumAdmin(admin.ModelAdmin):
    list_display = ("name", "subject", "kind", "grade_level", "is_active")
    list_filter = ("subject", "kind", "is_active")
    list_editable = ("is_active",)
    raw_id_fields = ("subject",)


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name", "curriculum", "code", "order")
    list_filter = ("curriculum",)
    search_fields = ("name", "code")
    list_editable = ("order",)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("skill", "operation", "operand_a", "operand_b", "visual_type", "difficulty", "correct_answer", "is_active", "order")
    list_filter = ("skill__curriculum", "operation", "visual_type", "difficulty", "is_active")
    search_fields = ("text",)
    list_editable = ("is_active",)


@admin.register(AudioAsset)
class AudioAssetAdmin(admin.ModelAdmin):
    list_display = ("slug", "category", "file_path")
    list_filter = ("category",)


@admin.register(StudentSkillProgress)
class StudentSkillProgressAdmin(admin.ModelAdmin):
    list_display = ("student", "skill", "mastery_level", "questions_attempted", "questions_correct")
    list_filter = ("skill__curriculum",)
    raw_id_fields = ("student", "skill")


@admin.register(QuestionAttempt)
class QuestionAttemptAdmin(admin.ModelAdmin):
    list_display = ("student", "question", "selected_answer", "is_correct", "created_at")
    list_filter = ("is_correct",)
    raw_id_fields = ("student", "question")
