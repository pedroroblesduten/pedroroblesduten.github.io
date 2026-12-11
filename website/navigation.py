"""Top navigation bar: Home, Publications, Paper a Day, Essays and Games."""
from __future__ import annotations

from dataclasses import dataclass

from flask import request, url_for


@dataclass(frozen=True)
class NavItem:
    label: str
    icon: str
    endpoints: tuple[str, ...]   # the first one is the link target; any of them marks the item active

    @property
    def url(self) -> str:
        return url_for(self.endpoints[0])

    @property
    def active(self) -> bool:
        return request.endpoint in self.endpoints


@dataclass(frozen=True)
class Tile:
    """A small box linking to one year or month (Publications, Paper a Day calendar)."""
    label: str             # "All", "2026" or "Dec"
    url: str | None        # None: nothing there, shown dimmed and not clickable
    selected: bool = False
    title: str = ""        # tooltip, e.g. "December 2026"


NAV_ITEMS = (
    NavItem("Home", "home", ("main.home",)),
    NavItem("Publications", "book-open", ("main.publications", "main.publications_year")),
    NavItem("Paper a Day", "calendar-days", ("posts.paper_a_day", "posts.paper_month", "posts.paper")),
    NavItem("Essays", "pen-line", ("posts.essays", "posts.essay")),
    NavItem("Games", "gamepad", ("main.games",)),
)
