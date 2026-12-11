"""Site pages: home, publications, CV and games."""
from __future__ import annotations

from flask import Blueprint, abort, render_template, url_for

from ..content import get_publications, group_by_year
from ..navigation import Tile

bp = Blueprint("main", __name__)


@bp.get("/")
def home():
    return render_template("pages/home.html")


# Page URLs end with "/" so the static build (build.py) can save them as
# folder/index.html, which every static host serves without configuration.

@bp.get("/publications/")
def publications():
    return _render_publications()


@bp.get("/publications/<int:year>/")
def publications_year(year: int):
    return _render_publications(year)


def _render_publications(year: int | None = None):
    """All publications (``year=None``) or one year's, with a row of year boxes on top."""
    groups = group_by_year(get_publications())  # newest year first
    years = [y for y, _pubs in groups if y is not None]
    if year is not None:
        if year not in years:
            abort(404)
        groups = [(y, pubs) for y, pubs in groups if y == year]

    tiles = []
    if years:
        tiles.append(Tile("All", url_for("main.publications"), selected=year is None, title="All publications"))
        tiles += [
            Tile(str(y), url_for("main.publications_year", year=y), selected=y == year, title=f"Publications from {y}")
            for y in years
        ]
    return render_template("pages/publications.html", groups=groups, tiles=tiles, year=year)


@bp.get("/cv/")
def cv():
    return render_template("pages/cv.html")


@bp.get("/games/")
def games():
    return render_template("pages/games.html")
