"""
Development settings for MindGrow.
"""
from .base import *  # noqa: F401, F403

DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "*"]

# Optional: use SQLite if DB_* not set (already in base)
# Keep Whitenoise for consistent static serving
