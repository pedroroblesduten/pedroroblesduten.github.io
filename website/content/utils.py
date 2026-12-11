"""Small helpers shared by the content modules."""
from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime
from typing import Any


def text(value: Any) -> str:
    """Stringify a YAML value, mapping ``None`` to an empty string."""
    return "" if value is None else str(value).strip()


def as_list(value: Any) -> list:
    """Wrap scalars in a list and drop empty entries."""
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [item for item in value if item not in (None, "")]
    return [value]


def to_ascii(value: str) -> str:
    return unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")


def slugify(value: str, max_length: int = 60) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", to_ascii(value).lower()).strip("-")
    return slug[:max_length].rstrip("-") or "item"


def humanize(stem: str) -> str:
    """``deep-learning_notes-01`` -> ``Deep Learning Notes 01`` (keeps acronyms intact)."""
    words = re.sub(r"[_\-\s]+", " ", stem).strip().split(" ")
    return " ".join(word[:1].upper() + word[1:] for word in words if word)


def to_date(value: Any) -> date | None:
    """Accept YAML dates and strings such as ``2026-05-14``."""
    if value in (None, ""):
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(str(value).strip(), fmt).date()
        except ValueError:
            continue
    return None
