"""
Curriculum views: subjects, learning flow, HTMX question load/submit, PDF progress report.
"""
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.views import View
from django.views.generic import DetailView, ListView, TemplateView
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from core.models import ClassEnrollment, StudentGuardian, User
from core.services.gamification import update_student_activity

from django.db.models import Count, Min, Q
from django.utils import timezone

from .models import Curriculum, Question, QuestionAttempt, Skill, Subject
from .services.adaptive_engine import AdaptiveEngine


class SubjectListView(LoginRequiredMixin, ListView):
    """List all active subjects (for students and teachers)."""

    model = Subject
    template_name = "curriculum/subject_list.html"
    context_object_name = "subjects"
    login_url = "core:login"

    def get_queryset(self):
        return Subject.objects.filter(is_active=True).order_by("order", "name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        progress_by_subject = {}
        if self.request.user.is_student:
            from .models import StudentSkillProgress
            progress = StudentSkillProgress.objects.filter(
                student=self.request.user
            ).select_related("skill", "skill__curriculum", "skill__curriculum__subject")
            for p in progress:
                sid = p.skill.curriculum.subject_id
                if sid is None:
                    continue
                if sid not in progress_by_subject:
                    progress_by_subject[sid] = {"skills": 0, "mastered": 0}
                progress_by_subject[sid]["skills"] += 1
                if p.mastery_level >= 0.8:
                    progress_by_subject[sid]["mastered"] += 1
        context["progress_by_subject"] = progress_by_subject
        context["subjects_with_progress"] = [
            {
                "subject": s,
                "skills_done": progress_by_subject.get(s.id, {}).get("skills", 0),
                "mastered": progress_by_subject.get(s.id, {}).get("mastered", 0),
            }
            for s in context["subjects"]
        ]
        return context


class SubjectDetailView(LoginRequiredMixin, DetailView):
    """Subject practice page: curriculum/skills overview and Start Practice."""

    model = Subject
    template_name = "curriculum/subject_detail.html"
    context_object_name = "subject"
    slug_url_kwarg = "slug"
    login_url = "core:login"

    def get_queryset(self):
        return Subject.objects.filter(is_active=True).prefetch_related(
            "curricula__skills",
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["curricula"] = self.object.curricula.filter(is_active=True).order_by("grade_level", "name")
        # Grade picker: 0=Pre-K .. 6=5th. ?grade= selects which curriculum to show.
        try:
            grade_param = self.request.GET.get("grade")
            selected_grade = int(grade_param) if grade_param is not None else None
        except (TypeError, ValueError):
            selected_grade = None
        context["selected_grade"] = selected_grade
        # Curricula with total question count (for "Pick your grade" cards)
        curricula_list = list(
            Curriculum.objects.filter(subject=self.object, is_active=True)
            .order_by("grade_level")
            .annotate(total_questions=Count("skills__questions", filter=Q(skills__questions__is_active=True), distinct=True))
        )
        context["curricula_with_counts"] = [
            {"curriculum": c, "total_questions": c.total_questions or 0, "grade_display": c.get_grade_display_short()}
            for c in curricula_list
        ]
        # When a grade is selected, show only skills for that curriculum
        if selected_grade is not None:
            context["selected_curriculum"] = next(
                (c for c in self.object.curricula.filter(is_active=True) if c.grade_level == selected_grade),
                None,
            )
            if context["selected_curriculum"]:
                context["skills"] = (
                    Skill.objects.filter(
                        curriculum=context["selected_curriculum"],
                        curriculum__is_active=True,
                    )
                    .annotate(active_questions=Count("questions", filter=Q(questions__is_active=True)))
                    .filter(active_questions__gt=0)
                    .select_related("curriculum")
                    .order_by("order", "name")[:50]
                )
            else:
                context["skills"] = []
        else:
            context["selected_curriculum"] = None
            context["skills"] = []
        if self.request.user.is_student:
            from .models import StudentSkillProgress
            context["progress_list"] = (
                StudentSkillProgress.objects.filter(
                    student=self.request.user,
                    skill__curriculum__subject=self.object,
                )
                .select_related("skill", "skill__curriculum")
                .order_by("-mastery_level", "skill__name")
            )
        else:
            context["progress_list"] = []
        return context


class CurriculumDetailView(LoginRequiredMixin, DetailView):
    """Show one curriculum and its skills (browse)."""

    model = Curriculum
    template_name = "curriculum/curriculum_detail.html"
    context_object_name = "curriculum"
    pk_url_kwarg = "id"
    login_url = "core:login"

    def get_queryset(self):
        return Curriculum.objects.filter(is_active=True).select_related("subject").prefetch_related("skills")


class ContinueLearningView(LoginRequiredMixin, View):
    """HTMX: load next adaptive question (optional subject slug)."""

    login_url = "core:login"

    def get(self, request):
        if not request.user.is_student:
            return HttpResponse(
                "<p class='text-slate-600'>Only students can practice questions.</p>",
                status=403,
            )
        subject_slug = request.GET.get("subject")
        try:
            skill_id = request.GET.get("skill")
            skill_id = int(skill_id) if skill_id else None
        except (TypeError, ValueError):
            skill_id = None
        try:
            grade_param = request.GET.get("grade")
            grade_level = int(grade_param) if grade_param not in (None, "") else None
        except (TypeError, ValueError):
            grade_level = None
        try:
            exclude_question_id = request.GET.get("exclude_question_id")
            exclude_question_id = int(exclude_question_id) if exclude_question_id else None
        except (TypeError, ValueError):
            exclude_question_id = None
        first_in_skill = request.GET.get("first_in_skill") == "1"
        engine = AdaptiveEngine(request.user, subject=subject_slug, skill_id=skill_id, grade_level=grade_level)
        question = engine.get_next_question(exclude_question_id=exclude_question_id)
        if not question:
            return render(
                request,
                "curriculum/partials/no_questions.html",
                {"subject": getattr(engine.curriculum, "subject", None) if engine.curriculum else None, "skill_id": skill_id},
            )
        curriculum = question.skill.curriculum
        student_name = (request.user.first_name or request.user.get_full_name() or request.user.username or "friend").strip() or "friend"
        profile = getattr(request.user, "student_profile", None)
        hero_emoji = profile.get_superhero_emoji() if profile else "🦸‍♂️"
        hero_name = profile.get_superhero_name() if profile else "Super Hero"
        # Show example when: (1) page sent first_in_skill=1 (just opened this topic), or (2) first time in this skill (0 attempts) and not coming from "Next".
        has_attempts_in_skill = QuestionAttempt.objects.filter(
            student=request.user,
            question__skill=question.skill,
        ).exists()
        is_example = (first_in_skill or (not has_attempts_in_skill and not exclude_question_id))
        if is_example:
            steps_before = question.get_solution_steps_before_answer()
            speech_before = ("Here is how we get the answer. " + " ".join(steps_before)) if steps_before else (
                ("Here is how we get the answer. " + question.explanation) if question.explanation else ""
            )
        else:
            steps_before = []
            speech_before = ""
        intro_speak = (
            f"Hi {student_name}! Listen to how we solve this, then choose your answer."
            if is_example
            else "Now try this one yourself. Listen to the question and each option, then choose your answer."
        )
        try_visual_parts = []
        try_visual_icon = ""
        try_visual_pool_list = []
        if not is_example and question.operand_a is not None and question.operand_b is not None:
            icon = question.get_visual_icon()
            op = question._normalized_operation()
            a, b = question.operand_a, question.operand_b
            if icon and op:
                try_visual_icon = icon
                if op == "add":
                    try_visual_parts = [{"type": "grouped_add", "a": a, "b": b, "icon": icon}]
                    try_visual_pool_list = list(range(a + b))
                elif op == "subtract":
                    try_visual_parts = [{"type": "grouped_sub", "a": a, "b": b, "icon": icon}]
                    try_visual_pool_list = list(range(a))
                elif op == "multiply":
                    try_visual_parts = [{"type": "grouped_mul", "num_groups": a, "group_size": b, "icon": icon, "group_indices": list(range(a))}]
                    try_visual_pool_list = list(range(a * b))
                elif op == "divide" and b:
                    gs = (a // b) if b else 0
                    try_visual_parts = [{"type": "grouped_div", "total": a, "num_groups": b, "icon": icon, "group_size": gs, "group_indices": list(range(b))}]
                    try_visual_pool_list = list(range(a))
        question_speak_text = question.get_verbal_question_text() or question.text or ""
        return render(
            request,
            "curriculum/partials/question_card.html",
            {
                "question": question,
                "question_speak_text": question_speak_text,
                "subject": curriculum.subject,
                "skill": question.skill,
                "skill_id": skill_id or question.skill_id,
                "grade_level": curriculum.grade_level,
                "student_name": student_name,
                "hero_emoji": hero_emoji,
                "hero_name": hero_name,
                "is_example": is_example,
                "intro_speak": intro_speak,
                "solution_steps_before": steps_before,
                "solution_speech_before": speech_before,
                "audio_question_url": question.get_audio_question_url(),
                "audio_explanation_url": question.get_audio_explanation_url(),
                "try_visual_parts": try_visual_parts,
                "try_visual_icon": try_visual_icon,
                "try_visual_pool_list": try_visual_pool_list,
            },
        )


class SubmitAnswerView(LoginRequiredMixin, View):
    """HTMX: submit answer, record attempt, return result and optionally next question."""

    login_url = "core:login"

    def post(self, request):
        if not request.user.is_student:
            return HttpResponse("Forbidden", status=403)
        question_id = request.POST.get("question_id")
        selected = request.POST.get("answer")
        if not question_id or not selected:
            return HttpResponse("Missing question_id or answer", status=400)
        question = get_object_or_404(Question, pk=question_id, is_active=True)
        try:
            skill_id = request.POST.get("skill_id")
            skill_id = int(skill_id) if skill_id else None
        except (TypeError, ValueError):
            skill_id = None
        subject_slug = request.POST.get("subject_slug")
        try:
            grade_param = request.POST.get("grade_level")
            grade_level = int(grade_param) if grade_param not in (None, "") else None
        except (TypeError, ValueError):
            grade_level = None
        engine = AdaptiveEngine(request.user, subject=subject_slug, skill_id=skill_id, grade_level=grade_level)
        attempt, is_correct = engine.record_attempt(question, selected)
        points_earned, total_points, current_streak, gamification_extras = update_student_activity(
            request.user, is_correct
        )
        next_question = engine.get_next_question()
        subject = question.skill.curriculum.subject
        skill_id = request.POST.get("skill_id") or question.skill_id
        solution_steps = list(question.get_solution_steps())  # ensure we have a list
        correct_answer_value = getattr(
            question, f"option_{question.correct_answer.lower()}", None
        ) or str(question.correct_answer)
        if not solution_steps:
            solution_steps = [f"The correct answer is {correct_answer_value}."]
        solution_speech_text = question.get_solution_speech_text()
        if not solution_speech_text and question.explanation:
            solution_speech_text = "Here is how we get the answer. " + question.explanation
        if not solution_speech_text:
            solution_speech_text = "Here is how we get the answer. The correct answer is " + str(correct_answer_value) + "."
        curriculum = question.skill.curriculum
        from curriculum.models import AudioAsset
        enc_slug = "encouragement_correct" if is_correct else "encouragement_try_again"
        enc_asset = AudioAsset.objects.filter(slug=enc_slug).first()
        encouragement_audio_url = enc_asset.get_audio_url() if enc_asset else ""
        return render(
            request,
            "curriculum/partials/answer_result.html",
            {
                "is_correct": is_correct,
                "correct_answer": question.correct_answer,
                "correct_answer_value": correct_answer_value,
                "question": question,
                "solution_steps": solution_steps,
                "solution_speech_text": solution_speech_text,
                "audio_explanation_url": question.get_audio_explanation_url(),
                "encouragement_audio_url": encouragement_audio_url,
                "points_earned": points_earned,
                "total_points": total_points,
                "current_streak": current_streak,
                "bonus_messages": gamification_extras.get("bonus_messages", []),
                "next_question": next_question,
                "subject": subject,
                "skill_id": skill_id,
                "grade_level": curriculum.grade_level,
            },
        )


class SkillProgressView(LoginRequiredMixin, TemplateView):
    """Student skill progress overview (for dashboard)."""

    template_name = "curriculum/skill_progress.html"
    login_url = "core:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if not self.request.user.is_student:
            context["progress_list"] = []
            context["progress_by_subject"] = {}
            context["progress_no_subject"] = []
            return context
        from .models import StudentSkillProgress
        qs = (
            StudentSkillProgress.objects.filter(student=self.request.user)
            .select_related("skill", "skill__curriculum", "skill__curriculum__subject")
            .order_by("skill__curriculum__subject__order", "-mastery_level", "skill__name")
        )
        context["progress_list"] = list(qs)
        progress_by_subject = {}
        progress_no_subject = []
        for p in context["progress_list"]:
            subj = p.skill.curriculum.subject
            if subj:
                if subj.id not in progress_by_subject:
                    progress_by_subject[subj.id] = {"subject": subj, "items": []}
                progress_by_subject[subj.id]["items"].append(p)
            else:
                progress_no_subject.append(p)
        context["progress_by_subject"] = progress_by_subject
        context["progress_no_subject"] = progress_no_subject
        return context


class AttemptHistoryView(LoginRequiredMixin, TemplateView):
    """Student attempt history with filter (daily/weekly/monthly/yearly). Show right/wrong, attempt #, redo."""

    template_name = "curriculum/attempt_history.html"
    login_url = "core:login"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if not self.request.user.is_student:
            context["attempts"] = []
            context["period"] = "month"
            return context
        period = self.request.GET.get("period", "month")
        now = timezone.now()
        if period == "today":
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end = now
        elif period == "week":
            start = now - timezone.timedelta(days=7)
            end = now
        elif period == "year":
            start = now - timezone.timedelta(days=365)
            end = now
        else:
            start = now - timezone.timedelta(days=30)
            end = now
        qs = (
            QuestionAttempt.objects.filter(
                student=self.request.user,
                created_at__gte=start,
                created_at__lte=end,
            )
            .select_related("question", "question__skill", "question__skill__curriculum", "question__skill__curriculum__subject")
            .order_by("-created_at")
        )
        attempts = list(qs)
        question_ids = list({a.question_id for a in attempts})
        if question_ids:
            all_same = (
                QuestionAttempt.objects.filter(student=self.request.user, question_id__in=question_ids)
                .order_by("question_id", "created_at", "id")
                .values_list("question_id", "created_at", "id")
            )
            by_q = {}
            for qid, c_at, aid in all_same:
                by_q.setdefault(qid, []).append((c_at, aid))
            for qid in by_q:
                by_q[qid].sort(key=lambda x: (x[0], x[1]))
            attempt_no_map = {}
            for qid, group in by_q.items():
                for n, (c_at, aid) in enumerate(group, 1):
                    attempt_no_map[aid] = n
        else:
            attempt_no_map = {}
        for a in attempts:
            a.attempt_number = attempt_no_map.get(a.id, 1)
        context["attempts"] = attempts
        context["period"] = period
        return context


class RedoQuestionView(LoginRequiredMixin, View):
    """HTMX: load a specific question by id for redo (same context as question_card)."""

    login_url = "core:login"

    def get(self, request):
        if not request.user.is_student:
            return HttpResponse("Forbidden", status=403)
        qid = request.GET.get("question_id")
        if not qid:
            return HttpResponse("Missing question_id", status=400)
        question = get_object_or_404(Question, pk=qid, is_active=True)
        curriculum = question.skill.curriculum
        subject = curriculum.subject
        student_name = (request.user.first_name or request.user.get_full_name() or request.user.username or "friend").strip() or "friend"
        profile = getattr(request.user, "student_profile", None)
        hero_emoji = profile.get_superhero_emoji() if profile else "🦸‍♂️"
        hero_name = profile.get_superhero_name() if profile else "Super Hero"
        steps_before = question.get_solution_steps_before_answer()
        speech_before = ("Here is how we get the answer. " + " ".join(steps_before)) if steps_before else ""
        question_speak_text = question.get_verbal_question_text() or question.text or ""
        return render(
            request,
            "curriculum/partials/question_card.html",
            {
                "question": question,
                "question_speak_text": question_speak_text,
                "subject": subject,
                "skill": question.skill,
                "skill_id": question.skill_id,
                "grade_level": curriculum.grade_level,
                "student_name": student_name,
                "hero_emoji": hero_emoji,
                "hero_name": hero_name,
                "solution_steps_before": steps_before,
                "solution_speech_before": speech_before,
                "audio_question_url": question.get_audio_question_url(),
                "audio_explanation_url": question.get_audio_explanation_url(),
            },
        )


def _get_progress_data_for_student(student):
    """Return progress_list, progress_by_subject, progress_no_subject for a student."""
    from .models import StudentSkillProgress
    qs = (
        StudentSkillProgress.objects.filter(student=student)
        .select_related("skill", "skill__curriculum", "skill__curriculum__subject")
        .order_by("skill__curriculum__subject__order", "-mastery_level", "skill__name")
    )
    progress_list = list(qs)
    progress_by_subject = {}
    progress_no_subject = []
    for p in progress_list:
        subj = p.skill.curriculum.subject
        if subj:
            if subj.id not in progress_by_subject:
                progress_by_subject[subj.id] = {"subject": subj, "items": []}
            progress_by_subject[subj.id]["items"].append(p)
        else:
            progress_no_subject.append(p)
    return progress_list, progress_by_subject, progress_no_subject


class ProgressReportPDFView(LoginRequiredMixin, View):
    """Generate PDF progress report. Student: own report. Parent/Teacher: ?student_id= for linked/class student."""

    login_url = "core:login"

    def get(self, request, student_id=None):
        user = request.user
        student = None
        if user.is_student:
            student = user
        elif student_id is not None:
            student = get_object_or_404(User, pk=student_id, role=User.Role.STUDENT)
            if user.is_parent:
                if not StudentGuardian.objects.filter(parent=user, student=student).exists():
                    raise PermissionDenied("You can only download progress for your linked children.")
            elif user.is_teacher:
                teacher_class_ids = list(
                    request.user.teaching_classes.values_list("id", flat=True)
                )
                if not ClassEnrollment.objects.filter(
                    class_model_id__in=teacher_class_ids, student=student
                ).exists():
                    raise PermissionDenied("You can only download progress for students in your classes.")
            else:
                raise PermissionDenied("Not allowed.")
        else:
            raise PermissionDenied("Specify a student or use as a student to download your own report.")

        progress_list, progress_by_subject, progress_no_subject = _get_progress_data_for_student(student)
        student_name = student.get_full_name() or student.username

        buffer = HttpResponse(content_type="application/pdf")
        buffer["Content-Disposition"] = f'attachment; filename="mindgrow-progress-{student.username}.pdf"'
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=1.5 * cm,
            leftMargin=1.5 * cm,
            topMargin=1.5 * cm,
            bottomMargin=1.5 * cm,
        )
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            name="ReportTitle",
            parent=styles["Heading1"],
            fontSize=16,
            spaceAfter=12,
        )
        heading_style = ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading2"],
            fontSize=12,
            spaceAfter=8,
        )
        body_style = styles["Normal"]

        story = [
            Paragraph("MindGrow Progress Report", title_style),
            Paragraph(f"Student: {student_name}", body_style),
            Spacer(1, 0.5 * cm),
        ]

        for sid, data in sorted(progress_by_subject.items(), key=lambda x: (getattr(x[1]["subject"], "order", 0), x[1]["subject"].name)):
            subj = data["subject"]
            story.append(Paragraph(f"{subj.name}", heading_style))
            rows = [["Skill", "Curriculum", "Mastery", "Correct / Attempted"]]
            for p in data["items"]:
                pct = int(round(p.mastery_level * 100))
                rows.append([
                    p.skill.name,
                    p.skill.curriculum.name,
                    f"{pct}%",
                    f"{p.questions_correct} / {p.questions_attempted}",
                ])
            t = Table(rows, colWidths=[4 * cm, 4 * cm, 2 * cm, 3 * cm])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("TOPPADDING", (0, 0), (-1, 0), 8),
                ("BACKGROUND", (0, 1), (-1, -1), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 1), (-1, -1), 9),
            ]))
            story.append(t)
            story.append(Spacer(1, 0.4 * cm))

        if progress_no_subject:
            story.append(Paragraph("Other", heading_style))
            rows = [["Skill", "Mastery", "Correct / Attempted"]]
            for p in progress_no_subject:
                pct = int(round(p.mastery_level * 100))
                rows.append([p.skill.name, f"{pct}%", f"{p.questions_correct} / {p.questions_attempted}"])
            t = Table(rows, colWidths=[6 * cm, 2 * cm, 3 * cm])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2563EB")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("TOPPADDING", (0, 0), (-1, 0), 8),
                ("BACKGROUND", (0, 1), (-1, -1), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 1), (-1, -1), 9),
            ]))
            story.append(t)

        if not progress_list:
            story.append(Paragraph("No progress recorded yet.", body_style))

        doc.build(story)
        return buffer


def _percent_to_letter(percent):
    """Grading scale: A 90-100, B 80-89, C 70-79, D 60-69, F below 60."""
    if percent >= 90:
        return "A"
    if percent >= 80:
        return "B"
    if percent >= 70:
        return "C"
    if percent >= 60:
        return "D"
    return "F"


def _grade_comment(letter):
    comments = {
        "A": "Excellent! Keep it up.",
        "B": "Good progress. You're doing well.",
        "C": "Satisfactory. Keep practicing to improve.",
        "D": "Needs improvement. More practice will help.",
        "F": "Keep trying! Practice makes perfect.",
    }
    return comments.get(letter, "")


class ReportCardPDFView(LoginRequiredMixin, View):
    """Download report card PDF with letter grades (A-D, F), comments, and mean grade."""

    login_url = "core:login"

    def get(self, request, student_id=None):
        user = request.user
        student = None
        if user.is_student:
            student = user
        elif student_id is not None:
            student = get_object_or_404(User, pk=student_id, role=User.Role.STUDENT)
            if user.is_parent:
                if not StudentGuardian.objects.filter(parent=user, student=student).exists():
                    raise PermissionDenied("You can only download report cards for your linked children.")
            elif user.is_teacher:
                teacher_class_ids = list(request.user.teaching_classes.values_list("id", flat=True))
                if not ClassEnrollment.objects.filter(class_model_id__in=teacher_class_ids, student=student).exists():
                    raise PermissionDenied("Not allowed.")
            else:
                raise PermissionDenied("Not allowed.")
        else:
            raise PermissionDenied("Specify a student or use as a student.")

        progress_list, progress_by_subject, progress_no_subject = _get_progress_data_for_student(student)
        student_name = student.get_full_name() or student.username
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(name="ReportTitle", parent=styles["Heading1"], fontSize=18, spaceAfter=14)
        heading_style = ParagraphStyle(name="SectionHeading", parent=styles["Heading2"], fontSize=12, spaceAfter=6)
        body_style = styles["Normal"]
        small_style = ParagraphStyle(name="Small", parent=styles["Normal"], fontSize=9)

        grades = []
        for p in progress_list:
            pct = int(round(p.mastery_level * 100))
            letter = _percent_to_letter(pct)
            grades.append((p, pct, letter))
        mean_pct = int(round(sum(g[1] for g in grades) / len(grades))) if grades else 0
        mean_letter = _percent_to_letter(mean_pct)
        mean_comment = _grade_comment(mean_letter)

        buffer = HttpResponse(content_type="application/pdf")
        buffer["Content-Disposition"] = f'attachment; filename="mindgrow-report-card-{student.username}.pdf"'
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=1.5*cm, leftMargin=1.5*cm, topMargin=1.5*cm, bottomMargin=1.5*cm)
        story = [
            Paragraph("MindGrow Report Card", title_style),
            Paragraph(f"Student: {student_name}", body_style),
            Spacer(1, 0.3*cm),
            Paragraph("Grading scale: A (90-100), B (80-89), C (70-79), D (60-69), F (below 60)", small_style),
            Spacer(1, 0.5*cm),
        ]
        rows = [["Subject", "Skill", "Score %", "Grade", "Comment"]]
        for p, pct, letter in grades:
            subj = p.skill.curriculum.subject
            subj_name = subj.name if subj else "—"
            rows.append([
                subj_name,
                p.skill.name,
                str(pct),
                letter,
                _grade_comment(letter),
            ])
        if rows:
            t = Table(rows, colWidths=[2.5*cm, 4*cm, 1.5*cm, 1.5*cm, 4*cm])
            t.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4A90E2")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                ("FONTSIZE", (0, 0), (-1, 0), 10),
                ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ("BACKGROUND", (0, 1), (-1, -1), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTSIZE", (0, 1), (-1, -1), 9),
            ]))
            story.append(t)
        story.append(Spacer(1, 0.6*cm))
        story.append(Paragraph(f"<b>Mean grade: {mean_letter}</b> ({mean_pct}%)", heading_style))
        story.append(Paragraph(mean_comment, body_style))
        if not grades:
            story.append(Paragraph("No grades yet. Complete some practice to get your report card.", body_style))
        doc.build(story)
        return buffer
