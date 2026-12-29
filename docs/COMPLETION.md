# Wave 3 completion report: local-appsec-range

Date: 29 December 2026

## Project description

Localhost-only application-security education range.

## Implemented features

- Synthetic SQLite lab data
- Four exercises with insecure and secure handlers
- Loopback bind enforcement
- Exercise documentation and architecture notes

## Tests executed

```sh
python -m pytest -q
```

## Actual test results

6 passed.

The suite verifies loopback refusal, SQL injection vs parameterized search, XSS escaping, IDOR denial, CSRF token requirement, and health.

## Remaining limitations

Compose was not started in this verification. The Python server is the primary path.

## Next development milestone

Wave 4 remains blocked until Wave 3 is accepted.
