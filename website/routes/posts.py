"""The two blog-style sections: "Paper a Day" and "Essays".

Each section lists the Markdown files of one folder in ``content/`` and gives
every post its own page. The titles and intro lines shown on the site are set here.
"""
from __future__ import annotations

from dataclasses import dataclass

from flask import Blueprint, abort, render_template

from ..content import get_posts, group_posts

bp = Blueprint("posts", __name__)


@dataclass(frozen=True)
class Section:
    folder: str          # folder inside content/ (also the URL prefix)
    title: str
    intro: str
    list_endpoint: str
    post_endpoint: str
    group_by: str        # list headings: "month" or "year"


PAPER_A_DAY = Section(
    folder="paper-a-day",
    title="Paper a Day",
    intro="I read one paper every day. Here I keep a short summary of each one and a brief analysis of what I took from it.",
    list_endpoint="posts.paper_a_day",
    post_endpoint="posts.paper",
    group_by="month",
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


def _render_list(section: Section):
    posts = get_posts(section.folder)
    return render_template(
        "pages/post_list.html",
        section=section,
        groups=group_posts(posts, by=section.group_by),
    )


def _render_post(section: Section, slug: str):
    posts = get_posts(section.folder)  # newest first
    index = next((i for i, post in enumerate(posts) if post.slug == slug), None)
    if index is None:
        abort(404)
    return render_template(
        "pages/post.html",
        section=section,
        post=posts[index],
        newer=posts[index - 1] if index > 0 else None,
        older=posts[index + 1] if index + 1 < len(posts) else None,
    )


@bp.get("/paper-a-day/")
def paper_a_day():
    return _render_list(PAPER_A_DAY)


@bp.get("/paper-a-day/<slug>/")
def paper(slug: str):
    return _render_post(PAPER_A_DAY, slug)


@bp.get("/essays/")
def essays():
    return _render_list(ESSAYS)


@bp.get("/essays/<slug>/")
def essay(slug: str):
    return _render_post(ESSAYS, slug)
