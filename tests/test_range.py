from __future__ import annotations

import urllib.error
import urllib.parse
import urllib.request

import pytest

from local_appsec_range.app import serve


def fetch(url: str, cookie: str | None = None, data: bytes | None = None) -> tuple[int, str]:
    headers = {}
    if cookie:
        headers["Cookie"] = cookie
    request = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            return response.status, response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8")


def test_server_refuses_non_loopback(tmp_path) -> None:
    with pytest.raises(ValueError, match="loopback"):
        serve("0.0.0.0", 0, tmp_path / "lab.sqlite")


def test_sql_injection_insecure_vs_secure(range_url: str) -> None:
    payload = urllib.parse.quote("%' OR '1'='1")
    insecure_status, insecure_body = fetch(f"{range_url}/insecure/search?q={payload}")
    secure_status, secure_body = fetch(f"{range_url}/secure/search?q={payload}")
    assert insecure_status == 200
    assert secure_status == 200
    assert insecure_body.count("<li>") > secure_body.count("<li>")
    assert secure_body.count("<li>") == 0


def test_xss_is_escaped_only_on_secure_path(range_url: str) -> None:
    payload = urllib.parse.quote("<script>lab</script>")
    _, insecure_body = fetch(f"{range_url}/insecure/greet?name={payload}")
    _, secure_body = fetch(f"{range_url}/secure/greet?name={payload}")
    assert "<script>lab</script>" in insecure_body
    assert "<script>lab</script>" not in secure_body
    assert "&lt;script&gt;lab&lt;/script&gt;" in secure_body


def test_idor_blocked_on_secure_path(range_url: str) -> None:
    insecure_status, insecure_body = fetch(f"{range_url}/insecure/notes/2", cookie="lab_user=alice")
    secure_status, _ = fetch(f"{range_url}/secure/notes/2", cookie="lab_user=alice")
    own_status, own_body = fetch(f"{range_url}/secure/notes/1", cookie="lab_user=alice")
    assert insecure_status == 200
    assert "Bob synthetic note" in insecure_body
    assert secure_status == 403
    assert own_status == 200
    assert "Alice synthetic note" in own_body


def test_csrf_required_on_secure_path(range_url: str) -> None:
    body = urllib.parse.urlencode({"display_name": "Alice Changed"}).encode()
    insecure_status, _ = fetch(
        f"{range_url}/insecure/profile", cookie="lab_user=alice", data=body
    )
    secure_status, secure_body = fetch(
        f"{range_url}/secure/profile", cookie="lab_user=alice", data=body
    )
    assert insecure_status == 200
    assert secure_status == 403
    assert "CSRF" in secure_body


def test_health(range_url: str) -> None:
    status, body = fetch(f"{range_url}/health")
    assert status == 200
    assert '"ok": true' in body
