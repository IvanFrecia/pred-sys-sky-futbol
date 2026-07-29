# Security Policy

## Supported versions

This is a personal open-source project. Security fixes are applied on a best-effort basis to the default branch (`main`).

## Reporting a vulnerability

Please **do not** open a public GitHub issue for security problems.

Instead, report privately via one of:

- [GitHub Security Advisories](https://github.com/IvanFrecia/pred-sys-sky/security/advisories/new) (preferred once the repo exists)
- Or contact the maintainer through the profile listed on [github.com/IvanFrecia](https://github.com/IvanFrecia)

Include:

1. Description of the issue
2. Steps to reproduce
3. Impact assessment (if known)
4. Suggested fix (optional)

You should receive an acknowledgment when practical. Please allow time for investigation before any public disclosure.

## Secrets in this project

- Never commit `.env`, API keys, or real passwords
- Optional Basic Auth for the web UI uses env / local JSON only (see `deploy/basic-auth-users.example.json`)
- Local development runs without auth by default

## Scope notes

This software is educational analytics tooling. It is not a production betting or trading system. Still, report auth bypasses, path traversal, or command-injection issues in the web/CLI bridge if you find them.
