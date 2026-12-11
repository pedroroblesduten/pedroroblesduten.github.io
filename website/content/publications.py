"""Publications, read from ``content/data/publications.yaml``."""
from __future__ import annotations

import re
from dataclasses import dataclass

from flask import current_app

from .assets import file_url, is_external
from .bibtex import ENTRY_TYPES, make_bibtex
from .loader import ContentError, load_data
from .utils import as_list, slugify, text


@dataclass
class Publication:
    id: str
    title: str
    authors: list[str]
    year: int | None
    venue: str = ""
    award: str = ""
    note: str = ""
    abstract: str = ""
    link: str | None = None   # the paper: a URL or a file in content/files/
    bibtex: str = ""


def _parse_authors(value: object) -> list[str]:
    if isinstance(value, str):
        return [p.strip() for p in re.split(r",|\band\b|&", value) if p.strip()]
    return [text(a) for a in as_list(value) if text(a)]


def _parse_year(value: object) -> int | None:
    match = re.search(r"\d{4}", text(value))
    return int(match.group()) if match else None


def _parse_link(raw: object, title: str) -> str | None:
    target = text(raw)
    if not target:
        return None
    url = file_url(target)
    if url is None:
        current_app.logger.warning("Publication %r: link points to a missing file: %s", title, target)
    return url


def _parse(entry: dict) -> Publication:
    title = text(entry.get("title"))
    authors = _parse_authors(entry.get("authors"))
    year = _parse_year(entry.get("year"))
    venue = text(entry.get("venue"))
    pub_type = text(entry.get("type")).lower()
    link = _parse_link(entry.get("link"), title)

    return Publication(
        id=text(entry.get("id")) or slugify(title, 48),
        title=title,
        authors=authors,
        year=year,
        venue=venue,
        award=text(entry.get("award")),
        note=text(entry.get("note")),
        abstract=text(entry.get("abstract")),
        link=link,
        bibtex=text(entry.get("bibtex")) or make_bibtex(
            title=title,
            authors=authors,
            year=year,
            venue=venue,
            pub_type=pub_type if pub_type in ENTRY_TYPES else "other",
            url=link if link and is_external(link) else None,
        ),
    )


def get_publications() -> list[Publication]:
    """All publications, newest year first (file order is kept within a year)."""
    raw = load_data("publications", default=[])
    if not isinstance(raw, list):
        raise ContentError("publications.yaml must be a list: every publication starts with '- title: ...'.")

    publications: list[Publication] = []
    seen: set[str] = set()
    for entry in raw:
        if not isinstance(entry, dict) or not text(entry.get("title")):
            continue
        pub = _parse(entry)
        base, n = pub.id, 2
        while pub.id in seen:
            pub.id, n = f"{base}-{n}", n + 1
        seen.add(pub.id)
        publications.append(pub)

    publications.sort(key=lambda p: p.year or 0, reverse=True)
    return publications


def group_by_year(publications: list[Publication]) -> list[tuple[int | None, list[Publication]]]:
    groups: dict[int | None, list[Publication]] = {}
    for pub in publications:
        groups.setdefault(pub.year, []).append(pub)
    return list(groups.items())
