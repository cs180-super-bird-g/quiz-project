# Minimal local account demo

Run from the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 run_auth_demo.py
```

Open http://127.0.0.1:5011/login.

For the initially empty demo database:

- Email: `demo@example.com`
- Password: `demo-password-123`

The runner seeds this account through the registration API, only when there are
no users. It binds to localhost and uses `QuizSite/db/auth-demo.sqlite`, separate
from the main database. Edits persist across restarts. If you change credentials,
use the new values next time; the runner does not reset them.

## The three views

1. **Login:** email, password, and Login.
2. **Current user:** JSON profile fields plus Edit details and Logout.
3. **Edit details:** name, email, current password, optional new password, Save,
   and Back. Blank new password means keep the existing password.

The debug view shows only `id`, `name`, `email`, and `time_created`.
It does not display passwords, password hashes, or bearer tokens.

## How the UI calls the API

| Action | Call | Body / client action |
| --- | --- | --- |
| Login | `POST /api/auth/login` | `{ "email": "demo@example.com", "password": "demo-password-123" }` |
| Restore on reload | `GET /api/auth/me` | Send saved bearer token; render the returned user |
| Save details | `PATCH /api/auth/me` | Send `name`, `email`, `current_password`, and optional `password` |
| Logout | `POST /api/auth/logout` | No body; revoke token before clearing client state |

JSON requests send `Content-Type: application/json`.
All calls except login send `Authorization: Bearer <token>`.

The client stores only the token in this tab's `sessionStorage`. It does not use
cookies (`fetch` explicitly sets `credentials: "omit"`). The server stores a
SHA-256 token hash, never the raw token. A successful new login replaces the old
token. There is no automatic token expiry or refresh-token endpoint.

A password change invalidates the token, returns to Login, and requires the new
password. Name/email-only edits keep the token active. A wrong current password
shows an error without logging out. An invalid token clears the client session.
A failed network request displays an error rather than claiming the save/logout
succeeded. A saved token is checked against `/api/auth/me` on reload.

## Where to look in the code

| File | Responsibility |
| --- | --- |
| `QuizSite/templates/auth_demo.html` | The three plain views |
| `QuizSite/static/auth_demo.js` | Forms, API calls, token handling, view changes |
| `QuizSite/api/accounts.py` | Request validation and JSON responses |
| `QuizSite/login.py`, `QuizSite/password.py` | Andrew's login helpers and password verification |
| `QuizSite/database_providers/sqlite.py` | Ruben's shared storage provider with email/token support |
| `run_auth_demo.py` | Local-only runner and first-run sample account |

Existing databases gain an `Email` column on first access. Existing accounts
without email can still log in through the API using `name`, then set their email
with a password-confirmed PATCH. The demo login form itself accepts email only.
Emails are unique case-insensitively; they are not verified by email delivery.
