"""Site pages: home, publications and CV."""
from __future__ import annotations

from flask import Blueprint, render_template

from ..content import get_publications, group_by_year

bp = Blueprint("main", __name__)


@bp.get("/")
def home():
    return render_template("pages/home.html")


# Page URLs end with "/" so the static build (build.py) can save them as
# folder/index.html, which every static host serves without configuration.

@bp.get("/publications/")
def publications():
    return render_template("pages/publications.html", groups=group_by_year(get_publications()))


@bp.get("/cv/")
def cv():
    return render_template("pages/cv.html")
