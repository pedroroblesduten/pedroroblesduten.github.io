"""Blog-style posts written as Markdown files (the "Paper a Day" and "Essays" pages).

Every ``.md`` file in a section folder (e.g. ``content/paper-a-day/``) is one post.
A post starts with a small YAML header between ``---`` lines (title, date...),
followed by the text in Markdown. Files starting with ``_`` (templates) and posts
with ``draft: true`` are not published.
"""
from __future__ import annotations

import dataclasses
import re
import threading
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import yaml
from flask import current_app

from .loader import ContentError
from .utils import as_list, humanize, slugify, text, to_date

_FRONT_MATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)
_DATE_PREFIX = re.compile(r"^(\d{4}-\d{2}-\d{2})[-_ ]*")
_H1 = re.compile(r"\A\s*#\s+(.+?)\s*#*\s*(?:\r?\n|\Z)")

MONTHS = ("January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December")


@dataclass(frozen=True)
class Post:
    slug: str
    title: str
    date: date
    body: str                      # Markdown source
    summary: str = ""              # one line, shown in the list
    authors: list[str] = field(default_factory=list)
    venue: str = ""
    link: str = ""                 # e.g. the paper being discussed
    draft: bool = False

    @property
    def authors_text(self) -> str:
        return ", ".join(self.authors)

    @property
    def authors_short(self) -> str:
        """"First Author et al." when there are more than three authors."""
        if len(self.authors) > 3:
            return f"{self.authors[0]} et al."
        return self.authors_text


def _split_front_matter(raw: str, path: Path) -> tuple[dict, str]:
    match = _FRONT_MATTER.match(raw)
    if not match:
        return {}, raw
    try:
        meta = yaml.safe_load(match.group(1)) or {}
    except yaml.YAMLError as exc:
        raise ContentError(f"Could not read the header of {path.parent.name}/{path.name}:\n{exc}") from exc
    if not isinstance(meta, dict):
        raise ContentError(f"The header of {path.parent.name}/{path.name} must contain 'key: value' lines.")
    return meta, raw[match.end():]


def _parse(path: Path) -> Post:
    raw = path.read_text(encoding="utf-8-sig")
    meta, body = _split_front_matter(raw, path)

    stem_date = _DATE_PREFIX.match(path.stem)
    stem = path.stem[stem_date.end():] if stem_date else path.stem

    title = text(meta.get("title"))
    if not title:  # fall back to a leading "# Title" line, then to the file name
        heading = _H1.match(body)
        if heading:
            title, body = heading.group(1), body[heading.end():]
        else:
            title = humanize(stem)

    post_date = (
        to_date(meta.get("date"))
        or (to_date(stem_date.group(1)) if stem_date else None)
        or date.fromtimestamp(path.stat().st_mtime)
    )
    authors = meta.get("authors")
    if isinstance(authors, str):
        authors = authors.split(",")
    return Post(
        slug=slugify(text(meta.get("slug")) or stem or title),
        title=title,
        date=post_date,
        body=body.strip(),
        summary=text(meta.get("summary") or meta.get("tldr")),
        authors=[text(a) for a in as_list(authors) if text(a)],
        venue=text(meta.get("venue")),
        link=text(meta.get("link")),
        draft=bool(meta.get("draft")),
    )


_cache: dict[Path, tuple[float, Post]] = {}
_lock = threading.Lock()


def _load(path: Path) -> Post:
    mtime = path.stat().st_mtime
    with _lock:
        cached = _cache.get(path)
        if cached is None or cached[0] != mtime:
            cached = (mtime, _parse(path))
            _cache[path] = cached
    return cached[1]


def get_posts(folder: str) -> list[Post]:
    """Published posts of ``content/<folder>``, newest first, with unique slugs."""
    base = Path(current_app.config["CONTENT_DIR"]) / folder
    if not base.is_dir():
        return []
    paths = [p for p in base.glob("*.md") if p.is_file() and not p.name.startswith(("_", "."))]
    posts = [(post, p.name) for p in paths if not (post := _load(p)).draft]
    posts.sort(key=lambda item: (item[0].date, item[1]), reverse=True)

    unique: list[Post] = []
    seen: set[str] = set()
    for post, _name in reversed(posts):  # oldest first, so existing URLs never change
        slug, n = post.slug, 2
        while slug in seen:
            slug, n = f"{post.slug}-{n}", n + 1
        seen.add(slug)
        unique.append(post if slug == post.slug else dataclasses.replace(post, slug=slug))
    return unique[::-1]


def group_posts(posts: list[Post], by: str = "month") -> list[tuple[str, list[Post]]]:
    """Group posts under headings such as "December 2026" (``by="month"``) or "2026"."""
    groups: dict[str, list[Post]] = {}
    for post in posts:
        label = f"{MONTHS[post.date.month - 1]} {post.date.year}" if by == "month" else str(post.date.year)
        groups.setdefault(label, []).append(post)
    return list(groups.items())


def posts_by_month(posts: list[Post]) -> dict[tuple[int, int], list[Post]]:
    """Posts keyed by ``(year, month)``. Given posts newest first, the newest month comes first."""
    months: dict[tuple[int, int], list[Post]] = {}
    for post in posts:
        months.setdefault((post.date.year, post.date.month), []).append(post)
    return months
