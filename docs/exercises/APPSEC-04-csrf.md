# APPSEC-04 — Cross-site request forgery

## Lesson

State-changing requests need an anti-CSRF token bound to the lab session.
A cookie alone is not proof that the user intended the change.

## Lab behavior

- `/insecure/profile` accepts a POST that changes the display name with only
  the lab cookie.
- `/secure/profile` requires a matching CSRF token issued by the secure form.

## Test expectation

A POST without a token succeeds on the insecure path and fails on the secure
path.
