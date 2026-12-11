"""Read YAML files from ``content/data``, re-reading them whenever they change."""
from __future__ import annotations

import copy
import threading
from pathlib import Path
from typing import Any

import yaml
from flask import current_app


class ContentError(RuntimeError):
    """Raised when a content file is malformed (shown as a friendly message on the site)."""


_cache: dict[Path, tuple[float, Any]] = {}
_lock = threading.Lock()


def data_path(name: str) -> Path:
    return Path(current_app.config["DATA_DIR"]) / f"{name}.yaml"


def load_data(name: str, default: Any = None) -> Any:
    """Return the parsed contents of ``content/data/<name>.yaml``.

    Missing or empty files yield ``default``. Results are cached per file and
    invalidated by modification time, so edits appear on the next page refresh
    without restarting the server.
    """
    path = data_path(name)
    try:
        mtime = path.stat().st_mtime
    except FileNotFoundError:
        return copy.deepcopy(default)

    with _lock:
        cached = _cache.get(path)
        if cached is None or cached[0] != mtime:
            try:
                with path.open(encoding="utf-8") as handle:
                    parsed = yaml.safe_load(handle)
            except yaml.YAMLError as exc:
                raise ContentError(f"Could not read {path.name}:\n{exc}") from exc
            cached = (mtime, parsed)
            _cache[path] = cached

    data = cached[1]
    return copy.deepcopy(default if data is None else data)
