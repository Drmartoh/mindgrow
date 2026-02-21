"""
Edge TTS: free, human-like text-to-speech via Microsoft Edge (no API key).
Use for question/explanation audio when ElevenLabs is not configured.
"""
import asyncio
import os
from django.conf import settings


# Natural-sounding English voice (friendly, clear for tutoring)
DEFAULT_VOICE = "en-US-JennyNeural"


def generate_tts(text: str, relative_path: str, voice: str | None = None) -> str | None:
    """
    Generate MP3 using Edge TTS, save under media, return relative path or None.
    relative_path: e.g. "audio/questions/q_123_question.mp3"
    """
    if not text or not text.strip():
        return None
    voice = voice or getattr(settings, "EDGE_TTS_VOICE", None) or os.environ.get("EDGE_TTS_VOICE", DEFAULT_VOICE)
    media_root = getattr(settings, "MEDIA_ROOT", None)
    if not media_root:
        return None
    full_path = os.path.join(media_root, relative_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)

    async def _generate():
        try:
            import edge_tts
            communicate = edge_tts.Communicate(text.strip(), voice)
            await communicate.save(full_path)
            return True
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning("Edge TTS failed: %s", e)
            return False

    try:
        ok = asyncio.run(_generate())
        return relative_path if ok else None
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning("Edge TTS failed: %s", e)
        return None
