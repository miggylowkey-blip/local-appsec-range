from __future__ import annotations

import threading
from collections.abc import Iterator
from pathlib import Path

import pytest

from local_appsec_range.app import serve


@pytest.fixture()
def range_url(tmp_path: Path) -> Iterator[str]:
    server = serve("127.0.0.1", 0, tmp_path / "lab.sqlite")
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    try:
        yield f"http://{host}:{port}"
    finally:
        server.shutdown()
        server.server_close()
