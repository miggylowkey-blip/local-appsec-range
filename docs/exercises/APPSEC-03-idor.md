# APPSEC-03 — Insecure direct object reference

## Lesson

Object identifiers are not authorization. The server must check that the
current lab user owns the requested record.

## Lab behavior

- Both paths use a synthetic `lab_user` cookie with value `alice` or `bob`.
- `/insecure/notes/<id>` returns any note.
- `/secure/notes/<id>` returns a note only when it belongs to the cookie user.

## Test expectation

Alice can read Bob's note on the insecure path and is denied on the secure
path.
