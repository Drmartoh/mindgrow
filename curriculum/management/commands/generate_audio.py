"""
Generate ElevenLabs TTS once; save MP3 to media and store path in DB.
Run: python manage.py generate_audio --type=all
      python manage.py generate_audio --type=questions --limit=10
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from curriculum.models import Question, Skill, AudioAsset
from curriculum.services.elevenlabs import generate_tts as elevenlabs_tts
from curriculum.services.edge_tts import generate_tts as edge_tts_generate


# Fixed phrases for welcome and encouragement (slug -> text)
WELCOME_PHRASES = [
    ("welcome", "Welcome to MindGrow! Let's learn something new today."),
]
ENCOURAGEMENT_PHRASES = [
    ("encouragement_correct", "Great job! You got it right."),
    ("encouragement_try_again", "Nice try! Let's see how we get the answer."),
    ("encouragement_keep_going", "Keep going! You're doing well."),
]


class Command(BaseCommand):
    help = "Generate TTS MP3s via ElevenLabs; save to media and store paths in DB (no real-time generation)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--type",
            choices=["questions", "skills", "encouragement", "welcome", "all"],
            default="all",
            help="What to generate",
        )
        parser.add_argument("--limit", type=int, default=0, help="Max questions/skills (0 = all)")

    def handle(self, *args, **options):
        gen_type = options["type"]
        limit = options["limit"]

        if gen_type in ("questions", "all"):
            self._generate_questions(limit)
        if gen_type in ("skills", "all"):
            self._generate_skills(limit)
        if gen_type in ("encouragement", "all"):
            self._generate_assets(ENCOURAGEMENT_PHRASES, AudioAsset.Category.ENCOURAGEMENT)
        if gen_type in ("welcome", "all"):
            self._generate_assets(WELCOME_PHRASES, AudioAsset.Category.WELCOME)

    def _get_tts(self):
        from django.conf import settings
        import os
        use_eleven = bool(getattr(settings, "ELEVENLABS_API_KEY", None) or os.environ.get("ELEVENLABS_API_KEY"))
        return elevenlabs_tts if use_eleven else edge_tts_generate

    def _generate_questions(self, limit):
        tts_fn = self._get_tts()
        if not (getattr(__import__("django.conf", fromlist=["settings"]).settings, "ELEVENLABS_API_KEY", None) or __import__("os").environ.get("ELEVENLABS_API_KEY")):
            self.stdout.write("Using Edge TTS (free, human-like voice). Set ELEVENLABS_API_KEY to use ElevenLabs.")
        qs = Question.objects.filter(is_active=True).order_by("id")
        if limit:
            qs = qs[:limit]
        for q in qs:
            with transaction.atomic():
                # Question read-aloud: use verbal form (e.g. "How many apples?") not repeated "Red apple, red apple..."
                text = q.get_verbal_question_text() or q.text
                if text:
                    rel = f"audio/questions/q_{q.pk}_question.mp3"
                    path = tts_fn(text, rel)
                    if path:
                        q.audio_question_path = path
                        q.save(update_fields=["audio_question_path"])
                        self.stdout.write(f"Question {q.pk} question audio: {path}")
                # Explanation / solution
                text = q.get_solution_speech_text()
                if text:
                    rel = f"audio/questions/q_{q.pk}_explanation.mp3"
                    path = tts_fn(text, rel)
                    if path:
                        q.audio_explanation_path = path
                        q.save(update_fields=["audio_explanation_path"])
                        self.stdout.write(f"Question {q.pk} explanation audio: {path}")

    def _generate_skills(self, limit):
        tts_fn = self._get_tts()
        qs = Skill.objects.all().order_by("id")
        if limit:
            qs = qs[:limit]
        for s in qs:
            text = (s.description or s.name or "").strip()
            if not text:
                text = f"Let's practice {s.name}."
            rel = f"audio/skills/skill_{s.pk}_intro.mp3"
            path = tts_fn(text, rel)
            if path:
                s.audio_intro_path = path
                s.save(update_fields=["audio_intro_path"])
                self.stdout.write(f"Skill {s.pk} intro: {path}")

    def _generate_assets(self, phrases, category):
        tts_fn = self._get_tts()
        for slug, text in phrases:
            rel = f"audio/assets/{slug}.mp3"
            path = tts_fn(text, rel)
            if path:
                obj, _ = AudioAsset.objects.update_or_create(
                    slug=slug,
                    defaults={"file_path": path, "text_used": text, "category": category},
                )
                self.stdout.write(f"Asset {slug}: {path}")
