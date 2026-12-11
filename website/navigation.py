"""Top navigation bar: Home, Publications, Paper a Day and Essays."""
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


NAV_ITEMS = (
    NavItem("Home", "home", ("main.home",)),
    NavItem("Publications", "book-open", ("main.publications",)),
    NavItem("Paper a Day", "calendar-days", ("posts.paper_a_day", "posts.paper_month", "posts.paper")),
    NavItem("Essays", "pen-line", ("posts.essays", "posts.essay")),
)
