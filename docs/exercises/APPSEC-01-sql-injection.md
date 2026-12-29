# APPSEC-01 — SQL injection

## Lesson

Untrusted input must never be concatenated into SQL. Parameterized queries keep
data from becoming code.

## Lab behavior

- `/insecure/search?q=` builds a SQL string from `q`.
- `/secure/search?q=` uses a bound parameter.

## Synthetic data

The lab database contains notes owned by `alice` and `bob`. No real records are
used.

## Test expectation

A tautology search returns more rows on the insecure path than on the secure
path. The secure path treats the input as a literal search string.
