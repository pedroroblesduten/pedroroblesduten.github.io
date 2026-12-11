"""Generate BibTeX entries for publications that do not provide their own."""
from __future__ import annotations

import re

from .utils import to_ascii

ENTRY_TYPES = {
    "conference": "inproceedings",
    "workshop": "inproceedings",
    "journal": "article",
    "thesis": "phdthesis",
    "preprint": "misc",
    "other": "misc",
}

VENUE_FIELDS = {
    "inproceedings": "booktitle",
    "article": "journal",
    "phdthesis": "school",
    "misc": "howpublished",
}

_STOPWORDS = {
    "a", "an", "the", "on", "of", "in", "for", "to", "and", "with", "via", "from",
    "towards", "toward", "is", "are", "do", "does", "how", "what", "when", "why",
}

_AUTHOR_MARKERS = "*†‡§"


def clean_author(name: str) -> str:
    return name.strip().rstrip(_AUTHOR_MARKERS).strip()


def _key_part(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", to_ascii(value).lower())


def citation_key(authors: list[str], year: int | None, title: str) -> str:
    first = clean_author(authors[0]).split() if authors else []
    surname = _key_part(first[-1]) if first else "anon"
    words = (_key_part(w) for w in re.split(r"[\s\-:/]+", title))
    keyword = next((w for w in words if w and w not in _STOPWORDS), "paper")
    return f"{surname}{year or ''}{keyword}"


def make_bibtex(
    *,
    title: str,
    authors: list[str],
    year: int | None,
    venue: str,
    pub_type: str,
    url: str | None = None,
) -> str:
    entry = ENTRY_TYPES.get(pub_type, "misc")
    fields: list[tuple[str, str]] = [
        ("title", "{" + title + "}"),  # double braces keep capitalisation
        ("author", " and ".join(clean_author(a) for a in authors)),
    ]
    if venue:
        fields.append((VENUE_FIELDS[entry], venue))
    if year:
        fields.append(("year", str(year)))
    if url:
        fields.append(("url", url))

    width = max(len(name) for name, _ in fields)
    body = ",\n".join(f"  {name.ljust(width)} = {{{value}}}" for name, value in fields)
    return f"@{entry}{{{citation_key(authors, year, title)},\n{body}\n}}"
