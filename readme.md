# Tool Of Open Testing
### Created by Super Birds G

TOOT is a program for basic study quizzes. Individuals can utilize the quizzing tools to assist in studying and reviewing target subjects. The emphasis of TOOT is to create a minimal design and a lack of bloat which allows quizzes to be made and shared without extraeous effort. The ideal case for this tool is for academic study groups or teachers to test their student's test taking capabilities.


## Key Features
TOOT is capable of large group testing and individual practice.

### Large Group Testing
TOOT large group testing is capable of testing amongst a group of recommended size 2 or more. There is a required minimum of two devices for a Host and a User/Tester.
The Host's screen should display either a lobby while waiting for other Users to join, or a screen containing a quiz question, answers, and the scoreboard.
The Testers will be able to see the question on their devices (Currently consider toggleable quiz hosting option), and should be able to select an answer. Testers are not required to be logged in as existing users.

### Individual Practice
TOOT individual practice allows users to interact in a quiz like environment on their own, through their local machine.
TOOT individual testing allows users to return to previously answered questions and target specific questions they may struggle with.


## UI Design

Utilizing [figma](https://www.figma.com/design/Ij1uOhgTbRjmuOuXg2gTSQ/TOOT?node-id=2-154&t=1cBO3dBv2NSg8OBK-0) as an early development reference.



## Run locally

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 initialize.py
python3 -m flask --app QuizSite/main run --debug
```

The shared SQLite file is `QuizSite/db/db.sqlite`. Both the API and Ruben's
`User`/`Quiz` models use the same provider and connection per Flask context.
Initialization also happens on first database access. `initialize.py` preserves
existing records. Set Flask's `DATABASE` config to use a different file.

Andrew's `login.py` and `password.py` handle registration/password verification
through this provider. New passwords use bcrypt; existing scrypt hashes still
work. Tokens and HTTP responses are handled by the API package.

## API and database layout

| Path | Purpose |
| --- | --- |
| `QuizSite/api/` | Account/quiz routes, bearer authentication, validation |
| `QuizSite/login.py`, `QuizSite/password.py` | Shared login and password helpers |
| `QuizSite/data_user.py`, `QuizSite/data_quiz.py`, `QuizSite/data_question.py` | Ruben's model classes and JSON serialization |
| `QuizSite/database_functions.py` | Resolves the shared provider per Flask context |
| `QuizSite/database_providers/sqlite.py` | All API/model database queries and transactions |
| `sql-def/users.sql`, `sql-def/quizes.sql` | Shared table definitions |

Quiz JSON now matches `Quiz.to_json()`: `quiz_id`, top-level `questions`, question
`keyword`, and choice `options`. The previous `id`/`quiz_data`/`type`/`choices`
quiz format is no longer accepted. Account responses still use `id`.

See [API schema](docs/api-schema.md), [login flow](docs/login-flow.md), and
[quiz flow](docs/quiz-flow.md). Model calls outside a request need
`with app.app_context():` so their connection can be closed properly.
`User.new_user(name, password)` now requires a password and creates an account
that can log in through the API.

## Existing databases

Ruben's existing database is used in place; initialization adds the missing
`Token`/`Email` columns and username/token/email indexes. Duplicate usernames that differ only
by case must be resolved before the unique index can be added.

If you used the old API database, stop the app and copy its data into the shared
format **before** initializing a new database:

```sh
python3 migrate_api_database.py QuizSite/quiz.sqlite QuizSite/db/db.sqlite
```

The destination must not already exist. The command preserves the source file,
IDs, password hashes, tokens, counters, and tags, and converts question fields.
If you already have both databases, this command does not merge them; choose a
new destination and explicitly configure `DATABASE` to that file for review.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

Tests use temporary databases and cover API flows, model/API round trips,
existing Ruben databases, legacy API migration, and transaction rollback.

## Minimal account UI reference

```sh
source .venv/bin/activate
python3 run_auth_demo.py
```

Open http://127.0.0.1:5011/login. On a fresh demo database, use
`demo@example.com` / `demo-password-123`.

The page has login, current-user debug details with Logout/Edit buttons,
and an edit form with Save. **Quiz API tests** opens plain create/load/edit/delete
controls, public listings, counter calls, and JSON responses; visitors can browse
from the login view too. It uses the real API, Andrew's password helpers,
and Ruben's database provider. The separate `QuizSite/db/auth-demo.sqlite`
persists edits; restarting does not reset your credentials.

See [the wiring guide](docs/auth-demo.md) and the commented
`QuizSite/static/auth_demo.js`. Authentication is **bearer only**, with the token
in this tab's `sessionStorage`; no login cookies are used.

## API database-query coverage

See [the route-to-query map](docs/api-db-queries.md). View and practice-start
POST endpoints now use Ruben's existing increment methods. The remaining
owner-list query is assigned to Ruben in [TODO #22](https://github.com/cs180-super-bird-g/quiz-project/issues/22).
