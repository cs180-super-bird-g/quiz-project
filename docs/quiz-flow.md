# Quiz flow

This guide describes how to call the current quiz API from logged-out and
logged-in client states. See [login flow](login-flow.md) for getting a token
and [API schema](api-schema.md) for complete field definitions.

## Access by login state

| Action | Logged out | Logged in as another user | Logged in as owner |
| --- | --- | --- | --- |
| List public quizzes | Yes | Yes | Yes |
| Open a public quiz by ID | Yes | Yes | Yes |
| Open an unlisted quiz by ID | Yes | Yes | Yes |
| Open a private quiz by ID | `404` | `404` | Yes |
| Create a quiz | `401` | Yes, owned by this user | Yes |
| Edit/remove a public or unlisted quiz | `401` | `403` | Yes |
| Edit/remove a private quiz | `401` | `404` | Yes |

Visibility values are `0` = private, `1` = unlisted, and `2` = public.
An ID in these examples, such as `12`, is the quiz's `quiz_id`, not a user ID.

## Logged-out browsing

1. Load the public list without a token:

```http
GET /api/quizzes
```

2. On `200`, render the returned array of quiz summaries. An empty array is valid.
   Each summary contains `quiz_id`, `title`, `description`, `owner_id`, timestamps,
   visibility, and counters. It does not include `questions`.
3. When a user selects a quiz, use its `quiz_id` to load the full quiz:

```http
GET /api/quizzes/12
```

4. On `200`, render `questions`. An unlisted quiz can be opened directly
   by a known ID, even though it is absent from the public list.
5. On `404`, show that the quiz is unavailable. The same response is used for
   missing quizzes and private quizzes the visitor cannot access.

If a logged-out user wants to create a quiz, send them through login or
registration first, then return to the quiz editor.

## Logged-in browsing

1. Obtain or validate the session as described in [login flow](login-flow.md).
2. Call `GET /api/quizzes` for the public list. It returns the same public-only
   results for everyone; logging in does not add private or unlisted quizzes.
3. Include the token when opening a quiz so the API can recognize its owner:

```http
GET /api/quizzes/12
Authorization: Bearer <token>
```

4. Compare the quiz's `owner_id` with the current user's `id` to decide whether
   to show edit/delete controls. The server also checks ownership on every write.

If an invalid token is supplied to the detail endpoint, it returns `401`, even
for a public quiz. Clear the invalid session and request login, or retry a read
without the token to continue as a visitor. Do not automatically retry writes.
The public list endpoint does not validate tokens; use `/api/auth/me` to check login state.

## Create a quiz

1. Require login. Keep an unsaved editor draft in client state.
2. Send the draft fields with the token:

```http
POST /api/quizzes
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Quick math",
  "description": "One practice question",
  "visibility": 0,
  "questions": [
    {
      "text": "What is 2 + 2?",
      "keyword": "choice",
      "options": [
        {
          "text": "4",
          "is_correct": true
        },
        {
          "text": "5",
          "is_correct": false
        }
      ]
    }
  ]
}
```

3. On `201`, use the returned Quiz object as the saved version. Keep its `quiz_id`
   for subsequent reads, edits, and removal. No follow-up GET is required.
4. Navigate to the quiz detail/editor using that ID.

Only `title` is required. Omitted description defaults to `""`, visibility to
private, and questions to `[]`. The server sets `owner_id`
from the token. Do not send IDs, ownership, timestamps, or counters in the body.

## Edit or publish a quiz

1. Load the latest quiz using `GET /api/quizzes/{id}` with the token.
2. Let the owner edit it.
3. Send only changed fields:

```http
PATCH /api/quizzes/12
Authorization: Bearer <token>
Content-Type: application/json

{
  "title": "Updated math quiz",
  "visibility": 2
}
```

4. On `200`, replace the client copy with the returned Quiz object.
   In this example, changing visibility to `2` publishes the quiz in the public list.

Use `1` for link-only access or `0` to make it private again. There is no separate
publish endpoint. Omitted fields keep their values. An empty PATCH is invalid.

To edit questions, include the **complete replacement** `questions` array. Sending only one edited question would remove the other questions.
For example, to intentionally clear all questions:

```json
{
  "questions": []
}
```

## Remove a quiz

1. Have the owner choose the quiz to remove.
2. Send its ID in the path and the token in the header. Do not send a JSON body:

```http
DELETE /api/quizzes/12
Authorization: Bearer <token>
```

3. On `204`, remove the quiz from client state and navigate away from its editor.
   Do not parse the empty response as JSON.
4. Future requests for that ID return `404`. Related tag entries are removed;
   the owner's account remains.

## Handling failures

| Status | Client action |
| --- | --- |
| `400` | Show the validation error and keep the unsaved draft |
| `401` | Clear the invalid session and ask for login; preserve the draft |
| `403` | Show that only the owner can make this change |
| `404` | Show that the quiz is unavailable; it may be missing or private |
| Network failure | Keep the draft; do not assume the write failed or succeeded |

If a create request has an uncertain network result, do not blindly repeat it:
a second successful POST creates another quiz. The API has no idempotency key.

## Current limits for the UI

- There is no list-my-quizzes endpoint. Keep the ID returned by creation for
  subsequent operations. This alone does not provide a persistent dashboard of
  all owned quizzes; the public list excludes private and unlisted quizzes.
- There are no play, answer-submission, score, or results endpoints yet.
  Fetching a quiz returns its answers along with its questions, so this API is
  suitable for loading content into an editor or practice UI, not secure scoring.
- Reading a quiz does not increment `views` or `practice_plays`; use the explicit
  counter calls below.

## Record a view or practice start

After successfully loading a quiz page, send:

```http
POST /api/quizzes/12/views
```

When the user actually starts practice, send:

```http
POST /api/quizzes/12/practice-plays
```

Send no body. Include `Authorization: Bearer <token>` if logged in; it is
required for an owner's private quiz. Visitors can record events on public or
unlisted quizzes. Each response is `200` with `quiz_id`, `views`, and
`practice_plays`. Each call adds one, so call once per UI event and do not blindly
retry an uncertain network result. These calls do not submit answers or scores.

Owner quiz discovery is tracked in [Ruben's database TODO #22](https://github.com/cs180-super-bird-g/quiz-project/issues/22).
