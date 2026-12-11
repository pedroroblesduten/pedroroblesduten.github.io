"""Favicon (generated from your initials), robots.txt and sitemap.xml."""
from __future__ import annotations

from flask import Blueprint, Response, redirect, url_for
from markupsafe import escape

from ..content import ContentError, get_posts, get_profile, get_publications, posts_by_month
from .posts import SECTIONS

bp = Blueprint("meta", __name__)

_FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="#7a1f3a"/>
<text x="32" y="{y}" text-anchor="middle" font-family="Inter, 'Segoe UI', Helvetica, Arial, sans-serif"
      font-weight="700" font-size="{size}" fill="#ffffff">{initials}</text>
</svg>"""

_PAGES = ("main.home", "main.publications", "main.cv", "main.games")


@bp.get("/favicon.svg")
def favicon():
    try:
        initials = get_profile().initials
    except ContentError:
        initials = "·"
    size = {1: 38, 2: 34}.get(len(initials), 24)  # as large as fits, to read well in a browser tab
    svg = _FAVICON.format(initials=escape(initials), size=size, y=round(32 + 0.36 * size))  # capitals centered
    return Response(svg, mimetype="image/svg+xml")


@bp.get("/favicon.ico")
def favicon_ico():
    return redirect(url_for("meta.favicon"))


@bp.get("/robots.txt")
def robots():
    body = f"User-agent: *\nAllow: /\nSitemap: {url_for('meta.sitemap', _external=True)}\n"
    return Response(body, mimetype="text/plain")


@bp.get("/sitemap.xml")
def sitemap():
    locations = [url_for(endpoint, _external=True) for endpoint in _PAGES]
    years = sorted({pub.year for pub in get_publications() if pub.year}, reverse=True)
    locations += [url_for("main.publications_year", year=year, _external=True) for year in years]
    for section in SECTIONS:
        posts = get_posts(section.folder)
        locations.append(url_for(section.list_endpoint, _external=True))
        if section.month_endpoint:
            locations += [
                url_for(section.month_endpoint, year=year, month=month, _external=True)
                for year, month in posts_by_month(posts)
            ]
        locations += [
            url_for(section.post_endpoint, slug=post.slug, _external=True)
            for post in posts
        ]
    urls = "".join(f"<url><loc>{escape(loc)}</loc></url>" for loc in locations)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
    )
    return Response(xml, mimetype="application/xml")
