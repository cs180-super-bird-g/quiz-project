# API routes and Ruben's database queries

API routes share the provider in `database_functions.py`. Quiz routes call the
`Quiz` model where appropriate; its methods use that same provider. There is no
second API database or duplicated counter SQL.

| API operation | Existing provider methods |
| --- | --- |
| Register | `new_user_data`, `get_user_data`, `set_user_token` |
| Login | `get_user_by_name` or `get_user_by_email`, `set_user_token` |
| Current user / public profile | `get_user_by_token`, `get_user_data` |
| Edit account | `get_user_by_token`, `update_account`, `get_user_data` |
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
updates. Account routes use `update_account` so clients cannot set authority or
other server-managed fields. No arbitrary database-query endpoint is exposed.

## Missing query — assigned to Ruben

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
