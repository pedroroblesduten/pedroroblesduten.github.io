"""Serve the user's files from ``content/files`` (photo, CV, papers)."""
from __future__ import annotations

from flask import Blueprint, current_app, request, send_from_directory

bp = Blueprint("files", __name__)


@bp.get("/files/<path:filename>")
def serve(filename: str):
    # send_from_directory rejects paths that escape the folder (e.g. "../").
    return send_from_directory(
        current_app.config["FILES_DIR"],
        filename,
        as_attachment=request.args.get("download") == "1",
    )
