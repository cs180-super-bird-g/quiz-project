# Simple API schema

`QuizSite/api/__init__.py` registers the account and quiz routes from `api/accounts.py`
and `api/quizzes.py`. They use the `users` and `quizzes` structure described in
`database-schema.txt`. SQLite connections are managed in `QuizSite/database.py`;
table definitions are in `QuizSite/schema.sql`.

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

Quiz summaries contain all Quiz fields except `quiz_data`.
Private quizzes are visible only to their owner. Unlisted quizzes can be
accessed by ID but do not appear in the public list.
Creating a quiz requires a signed-in user; editing or deleting requires its owner.
Protected routes use the bearer token described below.

## Account routes

| Method | Route | Request body | Success response |
| --- | --- | --- | --- |
| POST | `/api/auth/register` | `name`, `password` | `201` Token and User |
| POST | `/api/auth/login` | `name`, `password` | `200` Token and User |
| GET | `/api/auth/me` | None; bearer token required | `200` User |
| PATCH | `/api/auth/me` | Account changes below; bearer token required | `200` Updated User |
| DELETE | `/api/auth/me` | `current_password`; bearer token required | `204` No body |
| POST | `/api/auth/logout` | None; bearer token required | `204` No body |
| GET | `/api/users/{id}` | None | `200` User |

Register and login use the same request shape:

```json
{
  "name": "alex",
  "password": "example-password"
}
```

Registration creates an account and signs it in. Both routes return:

```json
{
  "token": "<random-token>",
  "token_type": "Bearer",
  "user": {
    "id": 1,
    "name": "alex",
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

`current_password` is required. Send `name`, `password`, or both; omitted
fields stay unchanged. Use the same name and password rules as registration.
Reject other fields and requests with no changes supplied with `400`.
A name owned by another user returns `409`; keeping your own name is allowed.
An incorrect current password returns `401` with
`{"error": "Invalid current password"}`.
Validate all changes before saving, so a failed request changes nothing.
Changing the password invalidates the token; log in again with the new
password. A name-only change keeps the token valid.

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
- Use the existing `users.auth` field for a salted password hash and
  `users.token` for a hash of the token. Never store plaintext passwords or tokens.
  Password hashing must use a password-hashing function, not a plain SHA hash.
- One active token per user: successful login replaces the previous token.
  Logout clears the stored token hash, immediately invalidating that token.
  A failed login does not change the existing token.
- Missing, malformed, or invalid tokens on protected routes return `401` with
  `{"error": "Invalid or missing token"}`. An empty stored token never authenticates.
- This minimal version has no automatic expiry or refresh tokens. A token
  stays valid until logout, the next successful login, a password change,
  or account removal.
- Use HTTPS outside local development. Do not put tokens in URLs or logs.
  Authentication responses use `Cache-Control: no-store`.

The API uses the documented database fields. The older Python model classes
still have placeholder methods; the routes use SQLite rows directly.

## User response

```json
{
  "id": 1,
  "name": "alex",
  "time_created": 1790000000
}
```

Do not include `auth`, `token`, or private user settings in this response.

## Quiz input

```json
{
  "title": "Quick math",
  "description": "Two practice questions",
  "visibility": 0,
  "quiz_data": {
    "questions": [
      {
        "type": "choice",
        "text": "What is 2 + 2?",
        "choices": [
          { "text": "4", "is_correct": true },
          { "text": "5", "is_correct": false }
        ]
      },
      {
        "type": "response",
        "text": "What is 3 + 3?",
        "answers": ["^6$"]
      }
    ]
  }
}
```

- `title`: required non-empty string when creating.
- `description`: string; defaults to `""`.
- `visibility`: existing enum values `0` = private, `1` = unlisted, `2` = public;
  defaults to `0`.
- `quiz_data`: object containing a `questions` array; defaults to
  `{"questions": []}`.
- Each question needs `type` and `text`. A `choice` question needs `choices`
  (objects with `text` and boolean `is_correct`); a `response` question needs
  `answers` (valid regex strings). Question text must be non-empty, and each
  question needs at least one choice or answer. Reject unknown question fields.
  Optional `time` and `value` are positive integers.
- For PATCH, omitted fields stay unchanged. Sending `quiz_data` replaces the
  entire question list. Require at least one editable field and validate all
  changes before saving. If supplied, `title` must remain non-empty.
- The server sets `id`, `owner_id`, timestamps, `views`, and `practice_plays`.
  Clients cannot set these fields. Reject unknown input fields.

### Create, edit, and remove a quiz

- Create: `POST /api/quizzes` with Quiz input; return the saved Quiz with `201`.
- Edit: `PATCH /api/quizzes/{id}` with only the fields to change, for example
  `{"title": "Updated math quiz"}`; return the saved Quiz with `200`.
- Remove: `DELETE /api/quizzes/{id}` with no body; delete the quiz and any
  existing `tag_map` entries for it, then return `204` with no body.

All three require a bearer token. Only the owner can edit or remove a quiz.
Return `404` for a missing quiz or a private quiz hidden from the caller;
return `403` when a visible quiz belongs to someone else. Removing a quiz
does not remove its owner. A later request for the removed quiz returns `404`.

## Quiz response

```json
{
  "id": 1,
  "title": "Quick math",
  "description": "A new quiz",
  "owner_id": 1,
  "time_created": 1790000000,
  "time_updated": 1790000000,
  "visibility": 0,
  "views": 0,
  "practice_plays": 0,
  "quiz_data": { "questions": [] }
}
```

This is a quiz-content API for editing and practice; question data includes
answers. A scored game would need a separate response that hides answers.

The JSON field `id` maps to `User.user_id` or `Quiz.quiz_id` in Python.
`quiz_data.questions` maps to `Quiz.questions`; question `type` maps to
`Question.keyword`, and `choices` maps to `ChoiceQuestion.options`.
These are API field mappings, not database changes.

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
| 409 | Username already taken, or account still owns quizzes |
