"""Publications, read from ``content/data/publications.yaml``."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from flask import current_app

from .assets import file_url, is_external
from .bibtex import ENTRY_TYPES, make_bibtex
from .loader import ContentError, load_data
from .utils import as_list, humanize, slugify, text

#: Link kinds in display order -> label.
LINK_LABELS: dict[str, str] = {
    "pdf": "PDF",
    "arxiv": "arXiv",
    "openreview": "OpenReview",
    "doi": "DOI",
    "code": "Code",
    "project": "Project",
    "slides": "Slides",
    "poster": "Poster",
    "video": "Video",
    "blog": "Blog",
    "data": "Data",
}

_PRIMARY_KINDS = ("pdf", "arxiv", "openreview", "doi", "project")


@dataclass(frozen=True)
class PubLink:
    kind: str
    label: str
    url: str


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
    links: list[PubLink] = field(default_factory=list)
    bibtex: str = ""

    @property
    def primary_url(self) -> str | None:
        """Where the title links to: the paper itself when available."""
        for kind in _PRIMARY_KINDS:
            for link in self.links:
                if link.kind == kind:
                    return link.url
        return self.links[0].url if self.links else None


def _parse_authors(value: object) -> list[str]:
    if isinstance(value, str):
        return [p.strip() for p in re.split(r",|\band\b|&", value) if p.strip()]
    return [text(a) for a in as_list(value) if text(a)]


def _parse_year(value: object) -> int | None:
    match = re.search(r"\d{4}", text(value))
    return int(match.group()) if match else None


def _parse_links(raw: object, title: str) -> list[PubLink]:
    if not isinstance(raw, dict):
        return []
    links: list[PubLink] = []
    for kind, target in raw.items():
        kind, target = str(kind).strip().lower(), text(target)
        if not target:
            continue
        url = file_url(target)
        if url is None:
            current_app.logger.warning("Publication %r: link %r points to a missing file", title, kind)
            continue
        links.append(PubLink(kind, LINK_LABELS.get(kind, humanize(kind)), url))
    order = list(LINK_LABELS)
    links.sort(key=lambda link: order.index(link.kind) if link.kind in order else len(order))
    return links


def _parse(entry: dict) -> Publication:
    title = text(entry.get("title"))
    authors = _parse_authors(entry.get("authors"))
    year = _parse_year(entry.get("year"))
    venue = text(entry.get("venue"))
    pub_type = text(entry.get("type")).lower()
    links = _parse_links(entry.get("links"), title)
    citation_url = next((l.url for l in links if l.kind in ("doi", "arxiv", "project") and is_external(l.url)), None)

    return Publication(
        id=text(entry.get("id")) or slugify(title, 48),
        title=title,
        authors=authors,
        year=year,
        venue=venue,
        award=text(entry.get("award")),
        note=text(entry.get("note")),
        abstract=text(entry.get("abstract")),
        links=links,
        bibtex=text(entry.get("bibtex")) or make_bibtex(
            title=title,
            authors=authors,
            year=year,
            venue=venue,
            pub_type=pub_type if pub_type in ENTRY_TYPES else "other",
            url=citation_url,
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
