"""
Adaptive engine: selects next question for a student based on skill progress and difficulty.
Avoids repeating the same questions by excluding recently attempted ones and randomizing.
"""
import random
from django.utils import timezone

from curriculum.models import (
    Curriculum,
    Skill,
    Question,
    StudentSkillProgress,
    QuestionAttempt,
    Subject,
)


class AdaptiveEngine:
    """
    Selects the next question for a student using mastery and difficulty.
    - Prefers skills with lower mastery (need practice).
    - Within a skill, prefers difficulty that matches current mastery.
    """

    def __init__(self, student, curriculum=None, subject=None, skill_id=None, grade_level=None):
        self.student = student
        self.skill_id = skill_id  # When set, only pick questions from this topic/skill
        self.grade_level = grade_level  # 0=Pre-K..6=5th; with subject, use that curriculum
        if curriculum is not None:
            self.curriculum = curriculum
        elif subject is not None:
            if isinstance(subject, Subject):
                qs = Curriculum.objects.filter(subject=subject, is_active=True)
            else:
                subj = Subject.objects.filter(slug=subject, is_active=True).first()
                qs = Curriculum.objects.filter(subject=subj, is_active=True) if subj else Curriculum.objects.none()
            if grade_level is not None:
                qs = qs.filter(grade_level=grade_level)
            self.curriculum = qs.order_by("grade_level", "id").first()
        else:
            self.curriculum = Curriculum.objects.filter(
                is_active=True
            ).select_related("subject").order_by("subject__order", "grade_level").first()
        if skill_id and self.curriculum:
            skill = Skill.objects.filter(pk=skill_id, curriculum=self.curriculum).first()
            if not skill:
                self.skill_id = None

    def get_next_question(self, exclude_question_id=None):
        """
        Return the next Question for this student, or None if no curriculum/questions.
        If skill_id was set, only questions from that topic (skill) are considered.
        exclude_question_id: optional question id to exclude (e.g. after showing it as example).
        """
        if not self.curriculum:
            return None

        if self.skill_id:
            skills = Skill.objects.filter(pk=self.skill_id, curriculum=self.curriculum)
        else:
            skills = Skill.objects.filter(curriculum=self.curriculum).order_by("order")
        if not skills.exists():
            return None

        # Build progress for each skill (mastery and last_attempted for spaced practice)
        progress_map = {}
        for sp in StudentSkillProgress.objects.filter(
            student=self.student,
            skill__in=skills,
        ).select_related("skill"):
            progress_map[sp.skill_id] = {"mastery": sp.mastery_level, "last_attempted": sp.last_attempted_at}

        # Prefer skill with lowest mastery; tie-break by least recently practiced (spaced practice)
        best_skill = None
        best_mastery = 2.0
        best_last_attempted = None

        for skill in skills:
            if not skill.questions.filter(is_active=True).exists():
                continue
            data = progress_map.get(skill.id, {"mastery": 0.0, "last_attempted": None})
            mastery = data["mastery"]
            last_attempted = data["last_attempted"]
            # Prefer lower mastery; if tied, prefer least recently practiced (spaced practice)
            take_this = mastery < best_mastery or (
                mastery == best_mastery
                and (
                    best_last_attempted is None
                    or last_attempted is None
                    or (last_attempted is not None and last_attempted < best_last_attempted)
                )
            )
            if take_this:
                best_mastery = mastery
                best_last_attempted = last_attempted
                best_skill = skill

        if not best_skill:
            return None

        # Exclude recently attempted questions (last 30 in this skill) so we get variety
        recent_ids = list(
            QuestionAttempt.objects.filter(
                student=self.student,
                question__skill=best_skill,
            )
            .order_by("-created_at")
            .values_list("question_id", flat=True)[:30]
        )
        # Also exclude a specific question id when requested (e.g. the example just shown)
        if exclude_question_id:
            try:
                recent_ids = list(recent_ids) + [int(exclude_question_id)]
            except (TypeError, ValueError):
                pass
        pool = best_skill.questions.filter(is_active=True).exclude(id__in=recent_ids)
        if not pool.exists():
            pool = best_skill.questions.filter(is_active=True)

        # Within skill: prefer difficulty matching mastery, then randomize for variety
        target_difficulty = self._target_difficulty(best_mastery)
        questions = list(pool)
        matching = [q for q in questions if q.difficulty == target_difficulty]
        choice_pool = matching if matching else questions
        return random.choice(choice_pool) if choice_pool else None

    def _target_difficulty(self, mastery):
        if mastery < 0.4:
            return Question.Difficulty.EASY
        if mastery < 0.7:
            return Question.Difficulty.MEDIUM
        return Question.Difficulty.HARD

    def record_attempt(self, question, selected_answer):
        """
        Record a QuestionAttempt and update StudentSkillProgress.
        Returns (attempt, is_correct).
        """
        is_correct = selected_answer.upper() == question.correct_answer
        attempt = QuestionAttempt.objects.create(
            student=self.student,
            question=question,
            selected_answer=selected_answer.upper(),
            is_correct=is_correct,
        )

        progress, _ = StudentSkillProgress.objects.get_or_create(
            student=self.student,
            skill=question.skill,
            defaults={"mastery_level": 0.0},
        )
        progress.questions_attempted += 1
        if is_correct:
            progress.questions_correct += 1
        # Mastery: fraction correct (running average)
        total = progress.questions_attempted
        correct = progress.questions_correct
        progress.mastery_level = min(1.0, correct / total) if total else 0.0
        progress.last_attempted_at = timezone.now()
        progress.save(update_fields=[
            "mastery_level", "questions_attempted", "questions_correct",
            "last_attempted_at", "updated_at",
        ])
        return attempt, is_correct
