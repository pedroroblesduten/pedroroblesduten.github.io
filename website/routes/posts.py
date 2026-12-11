"""The two blog-style sections: "Paper a Day" and "Essays".

Each section lists the Markdown files of one folder in ``content/`` and gives
every post its own page. The titles and intro lines shown on the site are set here.

Paper a Day is browsed with a calendar: one page per month
(``/paper-a-day/2026/12/``), with the years in a column and the twelve months
beside them. ``/paper-a-day/`` shows the most recent month.
"""
from __future__ import annotations

from dataclasses import dataclass

from flask import Blueprint, abort, render_template, url_for

from ..content import MONTHS, Post, get_posts, group_posts, posts_by_month

bp = Blueprint("posts", __name__)


@dataclass(frozen=True)
class Section:
    folder: str          # folder inside content/ (also the URL prefix)
    title: str
    intro: str
    list_endpoint: str
    post_endpoint: str
    group_by: str        # list headings: "month" or "year"
    month_endpoint: str | None = None  # set: browse month by month with a calendar


PAPER_A_DAY = Section(
    folder="paper-a-day",
    title="Paper a Day",
    intro="I read one paper every day. Here I keep a short summary of each one and a brief analysis of what I took from it.",
    list_endpoint="posts.paper_a_day",
    post_endpoint="posts.paper",
    group_by="month",
    month_endpoint="posts.paper_month",
)

ESSAYS = Section(
    folder="essays",
    title="Essays",
    intro="Essays and opinions on research, academia and other topics.",
    list_endpoint="posts.essays",
    post_endpoint="posts.essay",
    group_by="year",
)

SECTIONS = (PAPER_A_DAY, ESSAYS)


@dataclass(frozen=True)
class CalendarBox:
    label: str             # "2026" or "Dec"
    url: str | None        # None when nothing was posted then
    selected: bool = False
    title: str = ""        # tooltip, e.g. "December 2026"


@dataclass(frozen=True)
class Calendar:
    years: list[CalendarBox]
    months: list[CalendarBox]


def _calendar(section: Section, months: dict[tuple[int, int], list[Post]], year: int, month: int) -> Calendar:
    """Years with posts (newest on top) and the twelve months of the selected year."""
    def month_url(y: int, m: int) -> str:
        return url_for(section.month_endpoint, year=y, month=m)

    latest_month: dict[int, int] = {}  # year -> its most recent month with posts
    for y, m in months:                 # newest first
        latest_month.setdefault(y, m)

    years = [
        CalendarBox(label=str(y), url=month_url(y, m), selected=y == year, title=f"{MONTHS[m - 1]} {y}")
        for y, m in latest_month.items()
    ]
    month_boxes = [
        CalendarBox(
            label=MONTHS[m - 1][:3],
            url=month_url(year, m) if (year, m) in months else None,
            selected=m == month,
            title=f"{MONTHS[m - 1]} {year}",
        )
        for m in range(1, 13)
    ]
    return Calendar(years=years, months=month_boxes)


def _render_list(section: Section):
    posts = get_posts(section.folder)
    return render_template(
        "pages/post_list.html",
        section=section,
        groups=group_posts(posts, by=section.group_by),
    )


def _render_month(section: Section, year: int | None = None, month: int | None = None):
    months = posts_by_month(get_posts(section.folder))
    if year is None:
        if not months:
            return render_template("pages/post_list.html", section=section, groups=[])
        year, month = next(iter(months))  # the most recent month
    elif (year, month) not in months:
        abort(404)

    selected = months[(year, month)]
    return render_template(
        "pages/post_list.html",
        section=section,
        groups=group_posts(selected, by="month"),
        calendar=_calendar(section, months, year, month),
        month_label=f"{MONTHS[month - 1]} {year}",
    )


def _render_post(section: Section, slug: str):
    posts = get_posts(section.folder)  # newest first
    index = next((i for i, post in enumerate(posts) if post.slug == slug), None)
    if index is None:
        abort(404)
    post = posts[index]
    if section.month_endpoint:  # back to the month this post belongs to
        back_url = url_for(section.month_endpoint, year=post.date.year, month=post.date.month)
    else:
        back_url = url_for(section.list_endpoint)
    return render_template(
        "pages/post.html",
        section=section,
        post=post,
        back_url=back_url,
        newer=posts[index - 1] if index > 0 else None,
        older=posts[index + 1] if index + 1 < len(posts) else None,
    )


@bp.get("/paper-a-day/")
def paper_a_day():
    return _render_month(PAPER_A_DAY)


@bp.get("/paper-a-day/<int:year>/<int(fixed_digits=2, min=1, max=12):month>/")
def paper_month(year: int, month: int):
    return _render_month(PAPER_A_DAY, year, month)


@bp.get("/paper-a-day/<slug>/")
def paper(slug: str):
    return _render_post(PAPER_A_DAY, slug)


@bp.get("/essays/")
def essays():
    return _render_list(ESSAYS)


@bp.get("/essays/<slug>/")
def essay(slug: str):
    return _render_post(ESSAYS, slug)
