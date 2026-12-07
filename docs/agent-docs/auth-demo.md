# Minimal local account demo

Run from the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 run_auth_demo.py
```

Open http://127.0.0.1:5011/api-demo.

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

The client stores its bearer token in this tab's `sessionStorage`. Requests use
`credentials: "same-origin"` so logout can clear the main page's auth cookie;
API authentication still requires the bearer header. The server stores a
SHA-256 token hash, never the raw token. A successful new login replaces the old
token. Sessions expire after 24 hours, and signing in renews access.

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
| `QuizSite/data_user.py`, `QuizSite/password.py` | Account model and password verification |
| `QuizSite/database_providers/sqlite.py` | Shared storage provider with email/token support |
| `run_auth_demo.py` | Local-only runner and first-run sample account |

Existing databases gain an `Email` column on first access. Existing accounts
without email can still log in through the API using `name`, then set their email
with a password-confirmed PATCH. The demo login form itself accepts email only.
Emails are unique case-insensitively; they are not verified by email delivery.

## Quiz API test view

From the logged-in view, click **Quiz API tests**. From Login, click **Browse
quizzes without login** to test visitor access. Both use the same page and API
helper; logged-in requests carry the existing bearer token.

- **List public quizzes** calls `GET /api/quizzes`; click an item to load it.
- **Quiz ID / Load quiz** calls `GET /api/quizzes/{id}`, including private quizzes
  when logged in as their owner. My quizzes lists all quizzes owned by the logged-in account.
- **New quiz / Create quiz** sends `POST /api/quizzes` with title, description,
  visibility, and the questions JSON array.
- **Save quiz** sends `PATCH /api/quizzes/{id}`. The questions array replaces the
  full list, so keep every question you want to retain.
- **Delete quiz** asks for confirmation, then sends `DELETE /api/quizzes/{id}`.
- **Record view / Record practice start** call the respective counter POST routes.
- **API response** shows the returned quiz or counters. Errors appear above the view.

Example questions field:

```json
[
  {
    "keyword": "choice",
    "text": "What is 2 + 2?",
    "options": [{"text": "4", "is_correct": true}]
  }
]
```

Visitors can read public/unlisted quizzes and record counters. Create requires
login; edit/delete controls are available only to the owner. The server enforces
these rules too. Back returns to the account or login view. Logout clears the
loaded quiz and its debug data. After a reload, reopen the quiz view and use its
ID to load a private/unlisted quiz.

The UI code is in `QuizSite/static/quiz_demo.js`; it reuses `api()` and `run()`
from `auth_demo.js`. All data comes from the existing API. There is no mock store
or new database query in this UI.

## Discovery controls

At /api-demo, use Search to find public quizzes by title or description. My quizzes
is enabled after login and lists all of your quizzes, including private/unlisted
ones. Selecting a result loads the existing editor. Logout clears the demo's
private list and editor. The client uses same-origin credentials so API logout
can clear an auth cookie as well as revoke the bearer token.
