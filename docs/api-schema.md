# Simple API schema

`QuizSite/api/__init__.py` registers the account and quiz routes from `api/accounts.py`
and `api/quizzes.py`. They use the `Users` and `Quizes` structure described in
`database-schema.txt`. SQLite connections are managed in `QuizSite/database.py`;
table definitions are in `sql-def/users.sql` and `sql-def/quizes.sql`.

All routes start with `/api`. Request and response bodies use JSON.
IDs are positive integers. Timestamps are Unix timestamps.

## Quiz routes

| Method | Route | Request body | Success response |
| --- | --- | --- | --- |
| GET | `/api/quizzes` | None | `200` Array of public quiz summaries |
| GET | `/api/quizzes/{id}` | None | `200` Quiz |
| POST | `/api/quizzes` | Quiz input | `201` Created Quiz |
| PATCH | `/api/quizzes/{id}` | Fields to change from Quiz input | `200` Updated Quiz |
| DELETE | `/api/quizzes/{id}` | None | `204` No body |
| POST | `/api/quizzes/{id}/views` | None | `200` Updated counters |
| POST | `/api/quizzes/{id}/practice-plays` | None | `200` Updated counters |

Quiz summaries contain all Quiz fields except `questions`.
Private quizzes are visible only to their owner. Unlisted quizzes can be
accessed by ID but do not appear in the public list.
Creating a quiz requires a signed-in user; editing or deleting requires its owner.
Protected routes use the bearer token described below.

## Account routes

| Method | Route | Request body | Success response |
| --- | --- | --- | --- |
| POST | `/api/auth/register` | `name`, `password`, optional `email` | `201` Token and User |
| POST | `/api/auth/login` | `email` or `name`, plus `password` | `200` Token and User |
| GET | `/api/auth/me` | None; bearer token required | `200` User |
| PATCH | `/api/auth/me` | Account changes below; bearer token required | `200` Updated User |
| DELETE | `/api/auth/me` | `current_password`; bearer token required | `204` No body |
| POST | `/api/auth/logout` | None; bearer token required | `204` No body |
| GET | `/api/users/{id}` | None | `200` User |

Register with a username and password, optionally including an email for email login:

```json
{
  "name": "alex",
  "email": "alex@example.com",
  "password": "example-password"
}
```

Login accepts exactly one identifier: `email` or `name`, plus `password`.
For example, `{"email": "alex@example.com", "password": "example-password"}`.
Existing username-based callers can still send `name` instead. Emails are trimmed,
lowercased, syntax-checked, and unique case-insensitively. This is an account
identifier, not a verified email; email verification/reset is not implemented.

Registration creates an account and signs it in. Both routes return:

```json
{
  "token": "<random-token>",
  "token_type": "Bearer",
  "user": {
    "id": 1,
    "name": "alex",
    "email": "alex@example.com",
    "time_created": 1790000000
  }
}
```

Send the token in the header on protected requests:

```http
Authorization: Bearer <random-token>
```

`GET /api/auth/me` returns the User response for the token's owner.
Quiz creation uses that user's ID as `owner_id`.

### Edit account

`PATCH /api/auth/me` edits only the signed-in user's account:

```json
{
  "current_password": "example-password",
  "name": "alex_new",
  "password": "new-example-password"
}
```

`current_password` is required. Send any of `name`, `email`, or `password`; omitted
fields stay unchanged. Use the same name and password rules as registration.
Reject other fields and requests with no changes supplied with `400`.
A name owned by another user returns `409`; keeping your own name is allowed.
An incorrect current password returns `401` with
`{"error": "Invalid current password"}`.
Validate all changes before saving, so a failed request changes nothing.
Changing the password invalidates the token; log in again with the new
password. A name/email-only change keeps the token valid. An email conflict returns `409` with
`{"error": "Email already taken"}`.

### Remove account

`DELETE /api/auth/me` removes only the signed-in user's account:

```json
{
  "current_password": "example-password"
}
```

Reject missing or invalid field types and unknown fields with `400`.
An incorrect password returns the same `401` error as account editing.
Remove the user's quizzes first: if any remain, return `409` with
`{"error": "Delete your quizzes before removing your account"}`.
Otherwise delete the account and invalidate its token. Return `204` with no
body. The deleted account can no longer log in.

### Basic rules

- `name` and `password` must be non-empty strings. Reject unknown fields.
  Trim names and compare them case-insensitively; never trim passwords.
  For registration, names are 3–30 letters, digits, or underscores and
  passwords are 15–128 characters, with a maximum of 72 UTF-8 bytes for bcrypt. Login accepts existing credentials.
- Registration assigns `USER` authority on the server. Clients cannot choose
  their ID, authority, or token. A taken name returns `409`.
- Invalid login credentials return `401` with
  `{"error": "Invalid name or password"}` for both unknown names and wrong passwords.
- Generate an opaque token from at least 32 cryptographically random bytes.
  Return the raw token only when registering or logging in.
- Use the existing `Users.PasswordHash` field for a salted password hash and
  `Users.Token` for a hash of the token. Never store plaintext passwords or tokens.
  Password hashing must use a password-hashing function, not a plain SHA hash.
- One active token per user: successful login replaces the previous token.
  Logout clears the stored token hash, immediately invalidating that token.
  A failed login does not change the existing token.
- Missing, malformed, or invalid tokens on protected routes return `401` with
  `{"error": "Invalid or missing token"}`. An empty stored token never authenticates.
- A token expires 24 hours after registration or login. Logout, a new login,
  a password change, or account removal can invalidate it sooner. Sign in again
  after expiry. Sessions issued before expiry was introduced also require login.
- Use HTTPS outside local development. Do not put tokens in URLs or logs.
  Authentication responses use `Cache-Control: no-store`.

Account routes use the User model and its public/account serializers. Quiz routes
use the Quiz model and its serializer. Both models use the shared provider,
and write routes wrap authentication and updates in one transaction.

## Public User response

```json
{
  "id": 1,
  "name": "alex",
  "time_created": 1790000000
}
```

Public `/api/users/{id}` responses omit email. Authenticated `/api/auth/me` and
registration/login responses add the owner's `email` (empty for older accounts
without one). Neither response includes passwords, hashes, tokens, or private settings;
only registration/login return a bearer token in the separate top-level `token` field.

## Quiz input

```json
{
  "title": "Quick math",
  "description": "Two practice questions",
  "visibility": 0,
  "questions": [
    {
      "keyword": "choice",
      "text": "What is 2 + 2?",
      "options": [
        {"text": "4", "is_correct": true},
        {"text": "5", "is_correct": false}
      ],
      "time": 30,
      "value": 5
    },
    {"keyword": "response", "text": "What is 3 + 3?", "answers": ["^6$"]}
  ]
}
```

- `title`: required non-empty string on creation.
- `description`: string; defaults to `""`.
- `visibility`: integer `0` = private, `1` = unlisted, `2` = public; defaults to `0`.
- `questions`: array; defaults to `[]`. A PATCH replaces the whole array.
- Questions need `keyword` and non-empty `text`. Choice questions need a non-empty
  `options` array with string `text` and boolean `is_correct`. Response questions
  need a non-empty `answers` array of valid regex strings.
- Optional question `time` and `value` must be positive integers and survive
  model/API serialization.
- A PATCH must contain at least one editable field. Omitted fields stay unchanged.
- Reject unknown fields. Clients cannot set IDs, ownership, timestamps, or counters.
- Create returns `201` with the saved Quiz. Edit returns `200` with the saved Quiz.
  Delete returns `204` without a body and removes associated tag entries.

## Quiz response

```json
{
  "quiz_id": 1,
  "title": "Quick math",
  "description": "A new quiz",
  "owner_id": 1,
  "time_created": 1790000000,
  "time_updated": 1790000000,
  "visibility": 0,
  "views": 0,
  "practice_plays": 0,
  "questions": []
}
```

This is the same format produced by `Quiz.to_json()` and accepted by
`Quiz.from_json()`. Store `quiz_id` for later API calls. User responses still use
`id`. The database stores questions inside `Quizes.QuizData`, but the HTTP API
exposes them as top-level `questions`.

The previous API quiz keys `id`, `quiz_data`, question `type`, and `choices` have
been replaced by `quiz_id`, `questions`, `keyword`, and `options`. Old request
keys are rejected; update callers rather than sending both formats.

Question responses include correct answers. There is no secure scoring or play
submission endpoint yet. Public listings omit questions, and reads do not
currently increment view/practice counters.

## View and practice counters

Call `POST /api/quizzes/{id}/views` when opening a quiz page, and
`POST /api/quizzes/{id}/practice-plays` when starting a practice attempt.
Neither takes a body; each successful call increments only its own counter by one.
Both return `200`:

```json
{"quiz_id": 1, "views": 3, "practice_plays": 1}
```

Public and unlisted quizzes allow visitors to record events without a token.
Private quizzes require their owner's bearer token. Missing/hidden quizzes return
`404`; a supplied invalid token returns `401`. Access is checked before the write.
These are simple event counts, not unique visitors or scored attempts. Repeated
POSTs increment again, so do not automatically retry an uncertain request.
GET requests remain read-only. The existing `Quiz.add_view()` and
`Quiz.add_practice_play()` methods perform the underlying provider increments.

See [database query coverage](api-db-queries.md) for the route/provider mapping
and the remaining owner-list query tracked in TODO #22.

## Errors

Use the same shape for all errors:

```json
{ "error": "Quiz not found" }
```

| Status | Meaning |
| --- | --- |
| 400 | Invalid JSON or field values |
| 401 | Invalid credentials, or missing/invalid bearer token |
| 403 | Signed in, but not allowed to perform the action |
| 404 | User or quiz not found (also used for private quizzes hidden from the caller) |
| 409 | Username/email already taken, or account still owns quizzes |

## Quiz discovery

`GET /api/quizzes?q=math` searches public quiz titles and descriptions using the
provider's case-insensitive SQLite LIKE matching. Omit `q` or send an empty value
to list all public quizzes. Search input is trimmed and limited to 200 characters;
longer input returns 400. SQL wildcard characters `%` and `_` retain LIKE semantics.

`GET /api/quizzes/mine` requires `Authorization: Bearer <token>` and lists every
quiz owned by that account, including private and unlisted quizzes. Client-supplied
owner IDs do not select another account. Both discovery routes return arrays of
quiz summaries ordered by quiz_id, without questions; no matches returns `[]`.

## Browser logout

API logout remains bearer-authenticated POST /api/auth/logout; it revokes the
stored token and clears the browser auth cookie when cookies are accepted by the
client. GET /logout shows a non-cached confirmation page without changing the
session. POST /logout checks a hidden token against the auth cookie, revokes that
token through User, clears the cookie, and redirects home. Invalid confirmation
returns 403. The API itself still does not authenticate requests using cookies.
