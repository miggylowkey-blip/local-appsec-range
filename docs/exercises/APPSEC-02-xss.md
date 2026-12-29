# APPSEC-02 — Reflected XSS

## Lesson

Untrusted input rendered into HTML must be escaped. Encoding is the defense,
not filtering a few characters.

## Lab behavior

- `/insecure/greet?name=` writes `name` into HTML unchanged.
- `/secure/greet?name=` escapes the same value.

## Test expectation

A name containing `<script>` appears raw on the insecure page and escaped on
the secure page.
