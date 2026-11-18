# API routes and database queries

Account routes and bearer authentication use `User` factories and methods; quiz
routes use `Quiz`. Both models access the shared provider in
`database_functions.py`. The API transaction wrapper also uses the provider
interface to group authentication checks and writes. SQLite exceptions are
translated into `DuplicateUserError` inside `SqliteProvider`, so account routes
do not depend on SQL column names or SQLite exception types.

| API operation | Provider methods called through the models |
| --- | --- |
| Register | `new_user_data`, `get_user_data`, `set_user_token` |
| Login | `get_user_by_name` or `get_user_by_email`, `set_user_token` |
| Current user / public profile | `get_user_by_token`, `get_user_data` |
| Edit account | `get_user_by_token`, `update_account` |
| Logout | `get_user_by_token`, `set_user_token` |
| Remove account | `get_user_by_token`, `user_has_quizzes`, `delete_user` |
| List public quizzes | `list_public_quizzes` |
| Read a quiz | `get_quiz_data` through `Quiz.from_id` |
| Create a quiz | `get_user_data`, `new_quiz_data`, `update_quiz_data` through `Quiz` |
| Edit a quiz | `get_quiz_data`, `update_quiz_data` through `Quiz` |
| Remove a quiz | `get_quiz_data`, `delete_quiz` |
| `POST /api/quizzes/{id}/views` | `get_quiz_data`, `increment_quiz_views` through `Quiz.add_view` |
| `POST /api/quizzes/{id}/practice-plays` | `get_quiz_data`, `increment_quiz_practice_plays` through `Quiz.add_practice_play` |

The model-level `update_user_data` method remains for general model metadata
updates. Account routes use `User.update_account` so clients cannot set authority or
other server-managed fields. No arbitrary database-query endpoint is exposed.

## Missing owner-list query

[GitHub TODO #22](https://github.com/cs180-super-bird-g/quiz-project/issues/22),
assigned to **@rselfucr**:

- Add `list_quizzes_by_owner(owner_id)` to the provider interface and SQLite implementation.
- Return all quizzes owned by that user, including private and unlisted quizzes,
  in the existing provider dictionary format, ordered by `QuizId`.
- Use a parameterized owner filter and test separation between two owners.

This supports the planned `GET /api/quizzes/mine` endpoint. The API will obtain
`owner_id` from the bearer token and return summaries without questions. It is
**not implemented yet**; the existing public list cannot substitute for it.

No additional tables or counter queries are needed for the current routes.
Auth/session work is tracked separately in issue #19 and integrated in PR #21.
