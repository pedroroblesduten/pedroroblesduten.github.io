"""The researcher's profile, read from ``content/data/profile.yaml``."""
from __future__ import annotations

from dataclasses import dataclass, field

from .loader import ContentError, load_data
from .utils import as_list, humanize, text

DEFAULT_NAME = "Your Name"

#: Known ``links`` keys -> (label, icon). Any other key is shown capitalized, with a link icon.
LINK_TYPES: dict[str, tuple[str, str]] = {
    "scholar": ("Google Scholar", "scholar"),
    "github": ("GitHub", "github"),
    "linkedin": ("LinkedIn", "linkedin"),
    "orcid": ("ORCID", "orcid"),
    "website": ("Website", "link"),
}


@dataclass(frozen=True)
class Link:
    label: str
    url: str
    icon: str


@dataclass
class Profile:
    name: str = DEFAULT_NAME
    role: str = ""
    affiliation: str = ""
    affiliation_url: str = ""
    location: str = ""
    email: str = ""
    bio: str = ""
    interests: list[str] = field(default_factory=list)
    contact: str = ""
    links: dict[str, str] = field(default_factory=dict)
    author_names: list[str] = field(default_factory=list)
    description: str = ""
    icon_letters: str = ""   # "initials" in profile.yaml: letters of the browser-tab icon

    @property
    def initials(self) -> str:
        """Letters of the browser-tab icon: "initials" from profile.yaml, or taken from the name."""
        if self.icon_letters:
            return self.icon_letters[:3]
        words = [w for w in self.name.replace("-", " ").split() if w[:1].isalpha()]
        if not words:
            return "·"
        return (words[0][0] + (words[-1][0] if len(words) > 1 else "")).upper()

    @property
    def link_list(self) -> list[Link]:
        links = []
        for key, url in self.links.items():
            label, icon = LINK_TYPES.get(key, (humanize(key), "link"))
            links.append(Link(label=label, url=url, icon=icon))
        return links


def get_profile() -> Profile:
    raw = load_data("profile", default={})
    if not isinstance(raw, dict):
        raise ContentError("profile.yaml must contain 'key: value' fields (see the comments in the file).")

    name = text(raw.get("name")) or DEFAULT_NAME
    author_names = [text(n) for n in as_list(raw.get("author_names")) if text(n)]
    if name not in author_names:
        author_names.insert(0, name)
    raw_links = raw.get("links") if isinstance(raw.get("links"), dict) else {}

    return Profile(
        name=name,
        role=text(raw.get("role")),
        affiliation=text(raw.get("affiliation")),
        affiliation_url=text(raw.get("affiliation_url")),
        location=text(raw.get("location")),
        email=text(raw.get("email")),
        bio=text(raw.get("bio")),
        interests=[text(i) for i in as_list(raw.get("interests")) if text(i)],
        contact=text(raw.get("contact")),
        links={str(k).strip().lower(): text(v) for k, v in raw_links.items() if text(v)},
        author_names=author_names,
        description=text(raw.get("description")) or f"Personal website of {name}.",
        icon_letters=text(raw.get("initials")),
    )
