"""CLI for the local education range."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from local_appsec_range.app import serve


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the localhost application-security range.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8088)
    parser.add_argument("--db", type=Path, default=Path("data/lab.sqlite"))
    args = parser.parse_args(argv)
    allow_container_bind = os.environ.get("APPSEC_ALLOW_CONTAINER_BIND") == "1"
    try:
        server = serve(args.host, args.port, args.db, allow_container_bind=allow_container_bind)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"local-appsec-range listening on http://{args.host}:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("shutting down")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
