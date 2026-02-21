"""
Fix English curricula: remove old skills (Vocabulary, Grammar, etc.) and ensure
each grade has exactly the 4 skills: Phonics, Pronunciation, Comprehension, Story Creation.
Run: python manage.py fix_english_curriculum
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from curriculum.models import Subject, Curriculum, Skill, Question

from .seed_english import get_english_skills_for_grade


def add_question(skill, order, text, a, b, c, d, correct, expl):
    """Same as seed_sample_data.add_question: upsert one English question."""
    Question.objects.update_or_create(
        skill=skill,
        text=text,
        defaults={
            "option_a": a,
            "option_b": b,
            "option_c": c or "",
            "option_d": d or "",
            "correct_answer": correct,
            "explanation": expl,
            "difficulty": Question.Difficulty.EASY,
            "order": order,
            "is_active": True,
        },
    )


# Grade levels must match Curriculum: 0=Pre-K, 1=K, 2=1st, 3=2nd, 4=3rd, 5=4th, 6=5th
GRADE_LEVELS = [
    (Curriculum.GRADE_PREK, "Pre-K"),
    (Curriculum.GRADE_K, "Kindergarten"),
    (Curriculum.GRADE_1, "1st Grade"),
    (Curriculum.GRADE_2, "2nd Grade"),
    (Curriculum.GRADE_3, "3rd Grade"),
    (Curriculum.GRADE_4, "4th Grade"),
    (Curriculum.GRADE_5, "5th Grade"),
]


class Command(BaseCommand):
    help = "Remove old English skills and seed only Phonics, Pronunciation, Comprehension, Story Creation per grade."

    def handle(self, *args, **options):
        subject = Subject.objects.filter(slug="english").first()
        if not subject:
            self.stdout.write(self.style.WARNING("English subject not found. Run seed_sample_data first."))
            return
        with transaction.atomic():
            for grade_level, grade_name in GRADE_LEVELS:
                eng_curr = Curriculum.objects.filter(
                    subject=subject,
                    grade_level=grade_level,
                    is_active=True,
                ).first()
                if not eng_curr:
                    eng_curr = Curriculum.objects.create(
                        subject=subject,
                        grade_level=grade_level,
                        name=f"{grade_name} English",
                        kind=Curriculum.Kind.CBC,
                        description="Phonics, pronunciation, comprehension, and story creation.",
                        is_active=True,
                    )
                    self.stdout.write("Created curriculum: %s" % eng_curr.name)
                else:
                    eng_curr.name = f"{grade_name} English"
                    eng_curr.description = "Phonics, pronunciation, comprehension, and story creation."
                    eng_curr.save(update_fields=["name", "description"])
                # Remove all existing skills for this grade so there’s no mix-up
                deleted = Skill.objects.filter(curriculum=eng_curr).delete()
                if deleted[0]:
                    self.stdout.write("  %s: removed %d old skill(s)." % (grade_name, deleted[0]))
                # Add the 4 skills for this grade
                for idx, (code_suf, skill_name, skill_description, questions) in enumerate(
                    get_english_skills_for_grade(grade_level), 1
                ):
                    code = "ENG-G%d-%s" % (grade_level, code_suf)
                    skill = Skill.objects.create(
                        curriculum=eng_curr,
                        code=code,
                        name=skill_name,
                        description=skill_description,
                        order=idx,
                    )
                    for i, (text, a, b, c, d, correct, expl) in enumerate(questions, 1):
                        add_question(skill, i, text, a, b, c, d, correct, expl)
                    self.stdout.write("  %s English: %s (%d questions)" % (grade_name, skill_name, len(questions)))
        self.stdout.write(self.style.SUCCESS("English curriculum fixed. Each grade now has Phonics, Pronunciation, Comprehension, Story Creation."))
