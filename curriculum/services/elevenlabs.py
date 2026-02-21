"""
ElevenLabs TTS: generate audio once, save as MP3 under media, store path in DB.
Not used during student sessions; run via management command.
"""
import os
from django.conf import settings


def generate_tts(text: str, relative_path: str) -> str | None:
    """
    Call ElevenLabs text-to-speech API, save MP3 to media, return relative path or None on failure.
    relative_path: e.g. "audio/questions/q_123_question.mp3"
    """
    if not (getattr(settings, "ELEVENLABS_API_KEY", None) or os.environ.get("ELEVENLABS_API_KEY")):
        return None
    if not text or not text.strip():
        return None

    api_key = getattr(settings, "ELEVENLABS_API_KEY", None) or os.environ.get("ELEVENLABS_API_KEY")
    voice_id = getattr(settings, "ELEVENLABS_VOICE_ID", None) or os.environ.get("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM")
    model_id = getattr(settings, "ELEVENLABS_MODEL_ID", None) or os.environ.get("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "xi-api-key": api_key,
        "Content-Type": "application/json",
        "Accept": "audio/mpeg",
    }
    payload = {
        "text": text.strip(),
        "model_id": model_id,
    }

    try:
        import requests
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
    except Exception as e:
        import logging
        logging.getLogger(__name__).warning("ElevenLabs TTS failed: %s", e)
        return None

    media_root = getattr(settings, "MEDIA_ROOT", None)
    if not media_root:
        return None
    full_path = os.path.join(media_root, relative_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "wb") as f:
        f.write(resp.content)
    return relative_path
