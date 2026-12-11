"""Generate a static copy of the site, ready for GitHub Pages (or any static host).

    python build.py                                   ->  build/, previewable at http://localhost:8000
    python build.py --url https://username.github.io  ->  build/ for the real address

Every page is rendered by the Flask app itself and saved as an HTML file
(``/publications/`` -> ``build/publications/index.html``). The CSS/JS and the
files in content/files are copied as they are. The build stops with a clear
message if a content file is broken, so a bad edit never reaches the live site.

Preview the result locally with:

    python -m http.server 8000 --directory build
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit

from website import create_app
from website.content import ContentError, get_posts, get_profile, get_publications
from website.routes.posts import SECTIONS

ROOT = Path(__file__).resolve().parent
_IGNORED_FILES = shutil.ignore_patterns("Thumbs.db", "desktop.ini", ".DS_Store", "__pycache__")
_LINK = re.compile(r'(?:href|src)="([^"]+)"')


class BuildError(RuntimeError):
    pass


def _output_path(out: Path, path: str) -> Path:
    """``/`` -> index.html, ``/essays/`` -> essays/index.html, ``/robots.txt`` -> robots.txt."""
    relative = path.lstrip("/")
    if relative == "" or relative.endswith("/"):
        relative += "index.html"
    return out / relative


def _write(target: Path, data: bytes) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)


def _check_content(app, base_url: str) -> None:
    """Read every content file once, so errors are reported before anything is written."""
    with app.test_request_context("/", base_url=base_url):
        profile = get_profile()
        get_publications()
        for section in SECTIONS:
            get_posts(section.folder)
    if profile.name == "Your Name":
        print("Note: profile.yaml still has the placeholder name 'Your Name'.")


def _find_broken_links(out: Path, prefix: str) -> list[str]:
    """Internal links/images in the generated pages that do not point to an existing file."""
    broken = []
    for page in out.rglob("*.html"):
        for link in _LINK.findall(page.read_text(encoding="utf-8")):
            link = html.unescape(link)
            if not link.startswith("/") or link.startswith("//"):
                continue  # external link, mailto:, #anchor...
            path = link.split("#", 1)[0].split("?", 1)[0]
            if prefix and path.startswith(prefix):
                path = path[len(prefix):]
            target = _output_path(out, path)
            if not (target.is_file() or (target / "index.html").is_file()):
                broken.append(f"{page.relative_to(out).as_posix()} -> {link}")
    return broken


def build(base_url: str, out: Path) -> int:
    app = create_app()
    base_url = base_url.rstrip("/")
    prefix = urlsplit(base_url).path.rstrip("/")  # "" for username.github.io, "/repo" for project pages

    _check_content(app, base_url)

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copytree(app.static_folder, out / "static", ignore=_IGNORED_FILES)
    files_dir = Path(app.config["FILES_DIR"])
    if files_dir.is_dir():
        shutil.copytree(files_dir, out / "files", ignore=_IGNORED_FILES)

    client = app.test_client()

    def fetch(path: str, expected: int = 200) -> bytes:
        response = client.get(path, base_url=base_url)
        if response.status_code != expected:
            raise BuildError(f"{path} returned HTTP {response.status_code} (expected {expected})")
        return response.get_data()

    # Every page is listed in the sitemap, so it doubles as the list of pages to render.
    sitemap = fetch("/sitemap.xml")
    _write(out / "sitemap.xml", sitemap)
    pages = 0
    for location in re.findall(r"<loc>([^<]+)</loc>", sitemap.decode("utf-8")):
        path = urlsplit(html.unescape(location)).path
        if prefix and path.startswith(prefix):
            path = path[len(prefix):] or "/"
        _write(_output_path(out, path), fetch(path))
        pages += 1

    for extra in ("/robots.txt", "/favicon.svg"):
        _write(_output_path(out, extra), fetch(extra))
    # GitHub Pages shows 404.html for any address that does not exist.
    _write(out / "404.html", fetch("/this-page-does-not-exist/", expected=404))
    # Tell GitHub Pages to publish the files as they are (no Jekyll processing).
    _write(out / ".nojekyll", b"")

    broken = _find_broken_links(out, prefix)
    for item in broken:
        print(f"Warning: broken link in {item}")

    print(f"Built {pages} pages for {base_url}/ into {out}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a static copy of the site")
    parser.add_argument("--url", default="http://localhost:8000",
                        help="public address of the site, e.g. https://username.github.io (default: %(default)s)")
    parser.add_argument("--out", default=str(ROOT / "build"), help="output folder (default: build/)")
    args = parser.parse_args()
    try:
        return build(args.url, Path(args.out).resolve())
    except ContentError as exc:
        print(f"Build stopped: a content file needs attention.\n{exc}", file=sys.stderr)
    except BuildError as exc:
        print(f"Build stopped: {exc}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
