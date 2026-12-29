# local-appsec-range

Localhost-only application-security education range with deliberately weak
examples, remediated counterparts, and automated tests.

## Purpose

Teach common web weaknesses and their defenses in an isolated lab that uses
synthetic data and never targets external systems.

## Problem

Security education often jumps to tooling before the defensive lesson is
clear. This range keeps each weakness next to its fix and a test.

## Features

- Loopback-only HTTP server
- Synthetic users and notes
- Four documented exercises: SQL injection, reflected XSS, IDOR, and CSRF
- Insecure and secure handlers for each exercise
- Tests that verify both the weak behavior and the correction
- Unprivileged container option bound to host loopback

## Architecture

See [docs/architecture.md](docs/architecture.md). Exercise notes are in
`docs/exercises/`.

## Technologies

- Python 3.11+
- SQLite
- pytest
- Docker Compose
- GitHub Actions

## Installation

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Configuration

No secrets are required. Lab cookies use synthetic usernames `alice` and
`bob`.

## Usage

```sh
appsec-range --host 127.0.0.1 --port 8088
```

Open `http://127.0.0.1:8088/`. Stop with Ctrl+C.

The server refuses non-loopback bind addresses.

## Testing

```sh
python -m pytest
```

## Security considerations

- Authorized local education only
- No scanning, credential theft, persistence, or remote exploitation
- Synthetic data only
- Host exposure, when using Compose, is limited to `127.0.0.1`

## Limitations

- The insecure handlers exist only to demonstrate the weakness
- This is not a production application and not a penetration-testing tool
- Compose packaging is optional; the Python server is the primary path

## Development status

Wave 3 education range. Local use only.

## Future improvements

- Additional OWASP lessons after these four remain covered by tests
- Optional browser walkthrough notes
