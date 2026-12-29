# Architecture

`local-appsec-range` is a localhost-only teaching application. It is not a
scanner, exploit framework, or remote testing tool.

## Boundaries

- Bind address: `127.0.0.1` only. The server refuses other hosts.
- Data: synthetic users, notes, and comments created at startup.
- Privilege: unprivileged process, no host inspection, no outbound targeting.
- Shutdown: Ctrl+C or `docker compose down`.

## Components

```text
CLI / Compose
    -> loopback HTTP server
        -> /                 exercise index
        -> /insecure/...     deliberately weak handlers
        -> /secure/...       remediated handlers
        -> SQLite in a temporary or local data file
tests
    -> start the same server on an ephemeral loopback port
    -> assert weak behavior on /insecure
    -> assert corrected behavior on /secure
```

## Exercises

| ID | Weakness | Insecure path | Secure path |
| --- | --- | --- | --- |
| APPSEC-01 | SQL injection | `/insecure/search` | `/secure/search` |
| APPSEC-02 | Reflected XSS | `/insecure/greet` | `/secure/greet` |
| APPSEC-03 | IDOR | `/insecure/notes/<id>` | `/secure/notes/<id>` |
| APPSEC-04 | CSRF | `/insecure/profile` | `/secure/profile` |

Each exercise has a document in `docs/exercises/` that states the defensive
lesson and the expected test.

## What this repository does not contain

- Payloads or procedures for third-party systems
- Credential theft, session hijacking against real users, stealth, or persistence
- Network scanning or remote exploitation
- Default credentials for any system other than the synthetic lab accounts
