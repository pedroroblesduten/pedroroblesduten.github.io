"""Friendly error pages (404 and malformed content files)."""
from __future__ import annotations

from flask import Flask, render_template

from ..content import ContentError


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(404)
    def not_found(_error):
        return render_template(
            "pages/error.html",
            code=404,
            title="Page not found",
            message="The page you are looking for does not exist or has been moved.",
        ), 404

    @app.errorhandler(ContentError)
    def content_error(error: ContentError):
        return render_template(
            "pages/error.html",
            code=500,
            title="A content file needs attention",
            message="One of the files in the content folder could not be read. Fix it, save, and refresh this page.",
            detail=str(error),
        ), 500
