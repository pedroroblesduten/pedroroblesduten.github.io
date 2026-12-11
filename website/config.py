"""Site configuration: content folders, conventional file names and server defaults."""
from __future__ import annotations

import os
from pathlib import Path

#: The ``site`` folder (project root).
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _env_flag(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    """Default configuration, tuned for local development."""

    # --- Content -------------------------------------------------------------
    CONTENT_DIR = Path(os.environ.get("SITE_CONTENT_DIR", PROJECT_ROOT / "content"))
    DATA_DIR = CONTENT_DIR / "data"      # editable texts (YAML)
    FILES_DIR = CONTENT_DIR / "files"    # photo, CV, papers

    # --- Conventional file names: replace the file to update the site -------
    # The most recently modified match wins, so dropping in a new photo is enough.
    PHOTO_STEMS = ("photo", "foto", "profile")
    PHOTO_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".avif", ".gif", ".svg")
    CV_FILENAMES = ("cv.pdf", "curriculo.pdf", "resume.pdf")

    # --- Server ----------------------------------------------------------------
    HOST = os.environ.get("SITE_HOST", "127.0.0.1")
    PORT = int(os.environ.get("SITE_PORT", "5000"))
    DEBUG = _env_flag("SITE_DEBUG", True)

    # Always serve fresh files while working locally (URLs are also cache-busted).
    SEND_FILE_MAX_AGE_DEFAULT = 0
    TEMPLATES_AUTO_RELOAD = True
