"""Synthetic lab database."""

from __future__ import annotations

import sqlite3
from pathlib import Path


def connect(path: Path) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def initialize(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            display_name TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY,
            owner TEXT NOT NULL,
            body TEXT NOT NULL
        );
        DELETE FROM users;
        DELETE FROM notes;
        INSERT INTO users(username, display_name) VALUES
            ('alice', 'Alice Lab'),
            ('bob', 'Bob Lab');
        INSERT INTO notes(id, owner, body) VALUES
            (1, 'alice', 'Alice synthetic note'),
            (2, 'bob', 'Bob synthetic note'),
            (3, 'alice', 'Another Alice note');
        """
    )
    conn.commit()
