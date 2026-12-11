"""HTTP routes, split into blueprints."""
from __future__ import annotations

from flask import Flask


def init_routes(app: Flask) -> None:
    from .errors import register_error_handlers
    from .files import bp as files_bp
    from .meta import bp as meta_bp
    from .pages import bp as pages_bp
    from .posts import bp as posts_bp

    app.register_blueprint(pages_bp)
    app.register_blueprint(posts_bp)
    app.register_blueprint(files_bp)
    app.register_blueprint(meta_bp)
    register_error_handlers(app)
