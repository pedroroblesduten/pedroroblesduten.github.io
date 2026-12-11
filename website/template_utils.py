"""Jinja filters, globals and the context shared by every template."""
from __future__ import annotations

import re
from datetime import date, datetime
from pathlib import Path

import markdown as md
from flask import Flask, current_app, url_for
from markupsafe import Markup, escape

from .content import ContentError, Profile, find_cv, get_profile, last_updated, photo_url
from .content.bibtex import clean_author
from .content.utils import to_ascii
from .icons import icon
from .navigation import NAV_ITEMS

_MONTHS = ("January", "February", "March", "April", "May", "June", "July",
           "August", "September", "October", "November", "December")
_MD_EXTENSIONS = ["extra", "sane_lists", "smarty"]
_EXTERNAL_LINK = re.compile(r'<a href="(https?://[^"]+)"')


# --- Filters -------------------------------------------------------------------------

def render_markdown(value: str | None) -> Markup:
    """Markdown -> HTML. External links open in a new tab."""
    if not value:
        return Markup("")
    html = md.markdown(str(value), extensions=_MD_EXTENSIONS, output_format="html")
    return Markup(_EXTERNAL_LINK.sub(r'<a href="\1" target="_blank" rel="noopener"', html))


def format_date(value: date | datetime | None, style: str = "month") -> str:
    """``month`` -> "Sep 2026", ``day`` -> "Sep 25, 2026", ``short`` -> "Sep 25",
    ``long`` -> "September 25, 2026"."""
    if not value:
        return ""
    month = _MONTHS[value.month - 1]
    if style == "long":
        return f"{month} {value.day}, {value.year}"
    if style == "day":
        return f"{month[:3]} {value.day}, {value.year}"
    if style == "short":
        return f"{month[:3]} {value.day}"
    return f"{month[:3]} {value.year}"


def _name_key(name: str) -> str:
    return re.sub(r"[^a-z]", "", to_ascii(name).lower())


def format_authors(authors: list[str], my_names: list[str]) -> Markup:
    """Comma-separated authors; your own name is highlighted, ``*``/``†`` become superscripts."""
    mine = {_name_key(n) for n in my_names}
    rendered = []
    for author in authors:
        name = clean_author(author)
        marker = author.strip()[len(name):].strip()
        sup = f"<sup>{escape(marker)}</sup>" if marker else ""
        if _name_key(name) in mine:
            rendered.append(f'<span class="me">{escape(name)}</span>{sup}')
        else:
            rendered.append(f"{escape(name)}{sup}")
    return Markup(", ".join(rendered))


# --- Globals ---------------------------------------------------------------------------

def asset_url(filename: str) -> str:
    """URL of a file in ``website/static`` with a cache-busting version."""
    path = Path(current_app.static_folder or "") / filename
    version = int(path.stat().st_mtime) if path.exists() else 0
    return url_for("static", filename=filename, v=version)


def _site_context() -> dict:
    """Variables available in every template."""
    content_error = None
    try:
        profile = get_profile()
    except ContentError as exc:
        profile, content_error = Profile(), str(exc)
    return {
        "profile": profile,
        "nav_items": NAV_ITEMS,
        "photo_url": photo_url(),
        "cv": find_cv(),
        "last_updated": last_updated(),
        "current_year": date.today().year,
        "content_error": content_error,
    }


def init_template_utils(app: Flask) -> None:
    app.jinja_env.trim_blocks = True
    app.jinja_env.lstrip_blocks = True
    app.jinja_env.globals.update(icon=icon, asset_url=asset_url)
    app.jinja_env.filters.update(
        markdown=render_markdown,
        date_fmt=format_date,
        authors=format_authors,
    )
    app.context_processor(_site_context)
