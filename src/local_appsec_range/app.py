"""Loopback teaching application with insecure and secure handlers."""

from __future__ import annotations

import secrets
import sqlite3
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from local_appsec_range.db import connect, initialize
from local_appsec_range.htmlutil import escape, page

LOOPBACK = {"127.0.0.1", "localhost", "::1"}


class RangeApp:
    def __init__(self, db_path: Path) -> None:
        self.conn = connect(db_path)
        initialize(self.conn)
        self.csrf_tokens: dict[str, str] = {}

    def user_from_cookie(self, header: str | None) -> str | None:
        if not header:
            return None
        cookie = SimpleCookie()
        cookie.load(header)
        morsel = cookie.get("lab_user")
        if morsel is None:
            return None
        username = morsel.value
        row = self.conn.execute(
            "SELECT username FROM users WHERE username = ?", (username,)
        ).fetchone()
        return None if row is None else str(row["username"])


def make_handler(app: RangeApp) -> type[BaseHTTPRequestHandler]:
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
            return

        def _send(self, code: int, body: bytes, content_type: str = "text/html; charset=utf-8") -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Lab-Scope", "localhost-education-only")
            self.end_headers()
            self.wfile.write(body)

        def _query(self) -> dict[str, str]:
            parsed = parse_qs(urlparse(self.path).query)
            return {key: values[0] for key, values in parsed.items() if values}

        def do_GET(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            query = self._query()
            user = app.user_from_cookie(self.headers.get("Cookie"))
            if path == "/health":
                self._send(200, b'{"ok": true}', "application/json")
                return
            if path == "/":
                self._send(200, page("local-appsec-range", INDEX_HTML))
                return
            if path == "/insecure/search":
                self._send(200, page("insecure search", insecure_search(app.conn, query.get("q", ""))))
                return
            if path == "/secure/search":
                self._send(200, page("secure search", secure_search(app.conn, query.get("q", ""))))
                return
            if path == "/insecure/greet":
                name = query.get("name", "lab-user")
                self._send(200, page("insecure greet", f"<h1>Hello {name}</h1>"))
                return
            if path == "/secure/greet":
                name = query.get("name", "lab-user")
                self._send(200, page("secure greet", f"<h1>Hello {escape(name)}</h1>"))
                return
            if path.startswith("/insecure/notes/"):
                self._send(*note_response(app.conn, path.rsplit("/", 1)[-1], user, enforce_owner=False))
                return
            if path.startswith("/secure/notes/"):
                self._send(*note_response(app.conn, path.rsplit("/", 1)[-1], user, enforce_owner=True))
                return
            if path == "/insecure/profile":
                self._send(200, page("insecure profile", profile_form(app.conn, user, csrf=None, action="/insecure/profile")))
                return
            if path == "/secure/profile":
                token = secrets.token_urlsafe(16)
                if user:
                    app.csrf_tokens[user] = token
                self._send(200, page("secure profile", profile_form(app.conn, user, csrf=token, action="/secure/profile")))
                return
            self._send(404, page("not found", "<p>Not found.</p>"))

        def do_POST(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            length = int(self.headers.get("Content-Length", "0"))
            form = parse_qs(self.rfile.read(length).decode("utf-8"))
            user = app.user_from_cookie(self.headers.get("Cookie"))
            display_name = (form.get("display_name") or [""])[0]
            if path == "/insecure/profile":
                self._send(*update_profile(app.conn, user, display_name, require_csrf=False, token=None, expected=None))
                return
            if path == "/secure/profile":
                token = (form.get("csrf") or [""])[0]
                expected = app.csrf_tokens.get(user or "")
                self._send(*update_profile(app.conn, user, display_name, require_csrf=True, token=token, expected=expected))
                return
            self._send(404, page("not found", "<p>Not found.</p>"))

    return Handler


INDEX_HTML = """
<h1>local-appsec-range</h1>
<p>Localhost education range. Synthetic data only.</p>
<ul>
<li><a href="/insecure/search?q=note">APPSEC-01 insecure search</a> · <a href="/secure/search?q=note">secure search</a></li>
<li><a href="/insecure/greet?name=alice">APPSEC-02 insecure greet</a> · <a href="/secure/greet?name=alice">secure greet</a></li>
<li>APPSEC-03 notes require cookie <code>lab_user=alice</code>: <a href="/insecure/notes/2">insecure</a> · <a href="/secure/notes/2">secure</a></li>
<li><a href="/insecure/profile">APPSEC-04 insecure profile</a> · <a href="/secure/profile">secure profile</a></li>
</ul>
"""


def insecure_search(conn: sqlite3.Connection, query: str) -> str:
    # Intentionally vulnerable: teaching example only.
    sql = f"SELECT id, owner, body FROM notes WHERE body LIKE '%{query}%'"
    try:
        rows = conn.execute(sql).fetchall()
    except sqlite3.Error as exc:
        return f"<p>query failed: {escape(str(exc))}</p>"
    return render_notes(rows, query, escaped=False)


def secure_search(conn: sqlite3.Connection, query: str) -> str:
    rows = conn.execute(
        "SELECT id, owner, body FROM notes WHERE body LIKE ?",
        (f"%{query}%",),
    ).fetchall()
    return render_notes(rows, query, escaped=True)


def render_notes(rows: list[sqlite3.Row], query: str, escaped: bool) -> str:
    shown = escape(query) if escaped else query
    items = "".join(
        f"<li>{escape(row['owner'])}: {escape(row['body'])}</li>" for row in rows
    )
    return f"<h1>Search</h1><p>Query: {shown}</p><ul>{items}</ul>"


def note_response(
    conn: sqlite3.Connection, note_id: str, user: str | None, *, enforce_owner: bool
) -> tuple[int, bytes]:
    if user is None:
        return 401, page("unauthorized", "<p>Set cookie lab_user to a synthetic lab account.</p>")
    if not note_id.isdigit():
        return 400, page("bad request", "<p>Note id must be numeric.</p>")
    row = conn.execute(
        "SELECT id, owner, body FROM notes WHERE id = ?", (int(note_id),)
    ).fetchone()
    if row is None:
        return 404, page("missing", "<p>Note not found.</p>")
    if enforce_owner and row["owner"] != user:
        return 403, page("forbidden", "<p>This note belongs to another lab user.</p>")
    body = f"<h1>Note {row['id']}</h1><p>Owner: {escape(row['owner'])}</p><p>{escape(row['body'])}</p>"
    return 200, page("note", body)


def profile_form(conn: sqlite3.Connection, user: str | None, csrf: str | None, action: str) -> str:
    if user is None:
        return "<p>Set cookie lab_user to a synthetic lab account.</p>"
    row = conn.execute(
        "SELECT display_name FROM users WHERE username = ?", (user,)
    ).fetchone()
    token_field = f'<input type="hidden" name="csrf" value="{escape(csrf)}">' if csrf else ""
    return (
        f"<h1>Profile for {escape(user)}</h1>"
        f"<p>Display name: {escape(row['display_name'])}</p>"
        f'<form method="post" action="{escape(action)}">'
        f"{token_field}"
        '<input name="display_name" value="">'
        '<button type="submit">Save</button></form>'
    )


def update_profile(
    conn: sqlite3.Connection,
    user: str | None,
    display_name: str,
    *,
    require_csrf: bool,
    token: str | None,
    expected: str | None,
) -> tuple[int, bytes]:
    if user is None:
        return 401, page("unauthorized", "<p>Missing lab user cookie.</p>")
    if require_csrf and (not token or not expected or token != expected):
        return 403, page("forbidden", "<p>Missing or invalid CSRF token.</p>")
    if not display_name.strip():
        return 400, page("bad request", "<p>display_name is required.</p>")
    conn.execute(
        "UPDATE users SET display_name = ? WHERE username = ?",
        (display_name.strip(), user),
    )
    conn.commit()
    return 200, page("updated", f"<p>Display name updated to {escape(display_name.strip())}.</p>")


def serve(host: str, port: int, db_path: Path, *, allow_container_bind: bool = False) -> ThreadingHTTPServer:
    if host not in LOOPBACK and not (allow_container_bind and host == "0.0.0.0"):
        raise ValueError("local-appsec-range binds to loopback only")
    app = RangeApp(db_path)
    return ThreadingHTTPServer((host, port), make_handler(app))
