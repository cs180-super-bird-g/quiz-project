# Account and login flow

This guide describes the current API calls and the client actions needed around
them. The minimal implementation is available at `/login`; see [local demo](auth-demo.md).
See [API schema](api-schema.md) for all fields and [quiz flow](quiz-flow.md)
for quiz operations.

## What goes where

| Value | Where to send it |
| --- | --- |
| Email and password | JSON body of login (username login remains supported) |
| Username, password, and optional email | JSON body of registration |
| Token returned by registration/login | `Authorization: Bearer <token>` header |
| Current password when editing/deleting an account | `current_password` in the JSON body |
| New username, email, or password | `name`, `email`, or `password` in the edit JSON body |
| Current user's ID | Read from the response; do not send it to `/api/auth/me` |

Use `Content-Type: application/json` when sending a JSON body. All paths below
are relative to the API host, locally `http://127.0.0.1:5000`.
The server does not set a login cookie: the client must attach the bearer token.
Keep the token and current user in client session state; do not keep passwords.
The reference page uses `sessionStorage` for the bearer token and sends requests
with `credentials: "same-origin"` so API logout can clear the main page's auth
cookie. API authentication itself still requires the bearer header.

## 1. Create an account

Send this request without an authorization header:

```http
POST /api/auth/register
Content-Type: application/json

{"name": "alex", "email": "alex@example.com", "password": "example-password"}
```

On `201`, the response has this shape:

```json
{
  "token": "<token>",
  "token_type": "Bearer",
  "user": {"id": 1, "name": "alex", "email": "alex@example.com", "time_created": 1790000000}
}
```

Store `token` and `user` in client session state and show the logged-in UI.
Registration already logs the user in; no separate login call is needed.
Names must be 3–30 ASCII letters, digits, or underscores. Names are trimmed and
matched case-insensitively. New passwords must be 15–128 characters and at most 72 UTF-8 bytes for bcrypt; they are not trimmed.
A taken name returns `409`; invalid input returns `400`.

## 2. Log in

1. Collect the email and password.
2. Send the following request without an authorization header.
3. On `200`, store the returned `token` and `user`, replacing any previous session.
4. Continue to the page the user wanted to open.

```http
POST /api/auth/login
Content-Type: application/json

{"email": "alex@example.com", "password": "example-password"}
```

The response shape is the same as registration. A separate `/api/auth/me` call
is unnecessary immediately after login because the response already includes the user.
A wrong email or password returns `401` with `{"error": "Invalid email or password"}`.
Username callers can instead send `name`; do not send both identifiers.
Show the error and let the user retry; a failed login does not revoke an existing token.

Only one token is active per account. A successful login invalidates the previous
token, including one used on another device. The new token expires after 24 hours.
Sign in again when it expires.

## 3. Check the session when opening the app

1. If the client has no token, show the logged-out UI. No API call is needed.
2. If it has a token, validate it before treating the user as logged in:

```http
GET /api/auth/me
Authorization: Bearer <token>
```

On `200`, use the returned User object as the current user. On `401`, discard
the token and current user and show the logged-out UI. A network failure does
not prove the token is invalid; show a connection error and allow a retry.

`GET /api/users/{id}` is public profile lookup, not a session check.

## 4. Edit the username or email

1. Require an active session and collect the current password and new name/email.
2. Send the request below.
3. On `200`, replace the current user with the returned User object.
4. Keep the current token: a name/email-only change does not log the user out.

```http
PATCH /api/auth/me
Authorization: Bearer <token>
Content-Type: application/json

{"current_password": "example-password", "name": "alex_new", "email": "new@example.com"}
```

## 5. Change the password

1. Collect the current password and new password.
2. Send this request with the existing token:

```http
PATCH /api/auth/me
Authorization: Bearer <token>
Content-Type: application/json

{"current_password": "example-password", "password": "new-example-password"}
```

3. On `200`, discard the client token and current user. The server has invalidated
   the token; the response contains a User object, not a replacement token.
4. Show login and call `POST /api/auth/login` with the new password to get a new token.

To change multiple fields, include `name`, `email`, and/or `password` in the same
PATCH body. After changing the password, log in using the updated email or name. Omitted fields stay unchanged.
Validation or name conflicts leave all fields and the existing token unchanged.

## 6. Log out

1. Send the current token to the server before clearing it locally:

```http
POST /api/auth/logout
Authorization: Bearer <token>
```

2. On `204`, clear the client token and current user and show the logged-out UI.
   There is no response body to parse as JSON.
3. On `401`, clear the client session too: that token is already invalid.

If there is no client token, just show the logged-out UI. If the logout request
fails due to the network, do not report server logout as confirmed; allow a retry.
Clearing local state alone does not revoke the server token.

## 7. Remove the account

1. Delete the account's quizzes first using the [quiz removal flow](quiz-flow.md#remove-a-quiz).
2. Collect the current password and send:

```http
DELETE /api/auth/me
Authorization: Bearer <token>
Content-Type: application/json

{"current_password": "example-password"}
```

3. On `204`, clear the client session and return to the logged-out UI.
4. On `409`, the account still owns quizzes. Leave the account intact and ask
   the user to remove those quizzes before trying again.

The API currently has no list-my-quizzes endpoint. A complete account-deletion
UI will need a way to discover all owned quizzes, including private and unlisted
ones; the public quiz list is not sufficient.

## Handling errors during edits or removal

Errors have the shape `{"error": "message"}`. Inspect both the status and message:

| Response | Client action |
| --- | --- |
| `400` | Fix the fields; do not change local user data |
| `401` / `Invalid current password` | Keep the session and ask for the correct password |
| `401` / `Invalid or missing token` | Clear the session and request login |
| `409` / `Username already taken` or `Email already taken` | Keep the session and choose another value |
| `409` / account still owns quizzes | Remove owned quizzes before removing the account |

Do not treat every `401` as a forced logout: a wrong current password does not
invalidate an otherwise valid token.
