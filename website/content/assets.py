"""Locate user-provided files (photo, CV, papers) and build their URLs.

Everything lives in ``content/files``. Replacing a file there updates the site:
URLs carry the file's modification time, so browsers never show a stale copy.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from flask import current_app, url_for

_EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "//", "#")


def files_dir() -> Path:
    return Path(current_app.config["FILES_DIR"])


def is_external(target: str) -> bool:
    return target.startswith(_EXTERNAL_PREFIXES)


def resolve_file(relpath: str) -> Path | None:
    """Absolute path of ``relpath`` inside the files folder, or ``None`` if missing/unsafe."""
    base = files_dir().resolve()
    candidate = (base / relpath.replace("\\", "/").lstrip("/")).resolve()
    if base not in candidate.parents:
        return None
    return candidate if candidate.is_file() else None


def relative_to_files(path: Path) -> str:
    return path.resolve().relative_to(files_dir().resolve()).as_posix()


def file_url(target: str | None, *, download: bool = False) -> str | None:
    """Cache-busted URL of a file in ``content/files``; external URLs pass through unchanged."""
    if not target:
        return None
    if is_external(target):
        return target
    path = resolve_file(target)
    if path is None:
        current_app.logger.warning("File not found in content/files: %s", target)
        return None
    params: dict[str, int] = {"v": int(path.stat().st_mtime)}
    if download:
        params["download"] = 1
    return url_for("files.serve", filename=relative_to_files(path), **params)


def _newest(paths: list[Path]) -> Path | None:
    return max(paths, key=lambda p: p.stat().st_mtime, default=None)


def find_photo() -> Path | None:
    """The profile photo: ``photo.*`` / ``foto.*`` (most recently modified wins)."""
    folder = files_dir()
    if not folder.is_dir():
        return None
    cfg = current_app.config
    stems = set(cfg["PHOTO_STEMS"])
    extensions = set(cfg["PHOTO_EXTENSIONS"])
    candidates = [
        p for p in folder.iterdir()
        if p.is_file() and p.stem.lower() in stems and p.suffix.lower() in extensions
    ]
    return _newest(candidates)


def photo_url() -> str:
    photo = find_photo()
    if photo is not None:
        return file_url(relative_to_files(photo)) or ""
    return url_for("static", filename="img/avatar.svg")


@dataclass(frozen=True)
class CVInfo:
    url: str
    download_url: str
    updated: datetime


def find_cv() -> CVInfo | None:
    """The CV PDF (``cv.pdf`` by default), or ``None`` when it has not been added yet."""
    candidates = [p for name in current_app.config["CV_FILENAMES"] if (p := resolve_file(name))]
    path = _newest(candidates)
    if path is None:
        return None
    rel = relative_to_files(path)
    return CVInfo(
        url=file_url(rel) or "",
        download_url=file_url(rel, download=True) or "",
        updated=datetime.fromtimestamp(path.stat().st_mtime),
    )


def last_updated() -> datetime:
    """Most recent modification among all content files (shown in the footer)."""
    root = Path(current_app.config["CONTENT_DIR"])
    times = [p.stat().st_mtime for p in root.rglob("*") if p.is_file()] if root.is_dir() else []
    return datetime.fromtimestamp(max(times)) if times else datetime.now()
