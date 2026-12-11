"""Start the website locally.

    python run.py                 ->  http://127.0.0.1:5000
    python run.py --port 8000     ->  http://127.0.0.1:8000
"""
from __future__ import annotations

import argparse

from website import create_app
from website.config import Config


def main() -> None:
    parser = argparse.ArgumentParser(description="Personal website - local server")
    parser.add_argument("--host", default=Config.HOST, help="interface to bind (default: %(default)s)")
    parser.add_argument("--port", type=int, default=Config.PORT, help="port (default: %(default)s)")
    parser.add_argument("--no-debug", action="store_true", help="disable auto-reload and the debugger")
    args = parser.parse_args()

    app = create_app()
    app.run(host=args.host, port=args.port, debug=Config.DEBUG and not args.no_debug)


if __name__ == "__main__":
    main()
