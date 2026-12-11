"""Personal academic website (Flask application factory)."""
from __future__ import annotations

from flask import Flask

from .config import Config


def create_app(config_object: type[Config] = Config) -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(config_object)

    from .routes import init_routes
    from .template_utils import init_template_utils

    init_template_utils(app)
    init_routes(app)
    return app
