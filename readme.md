# Tool Of Open Testing
### Created by CS180 Fall 2026 Team 8 "Super Birds G"

TOOT is a flask web service for creating and sharing basic study quizzes. The design emphasis of TOOT is to allow users to do this with minimal bloat and effort. The ideal use cases are for students or other individuals creating personal study tests, or for instructors creating review quizzes for their students.

## Key Features

TOOT supports account creation, quiz management, quiz discovery, and individual practice

### Account Creation

Users can create accounts which they can use to create quizzes.

### Quiz Management

With an account, users can create quizzes, optionally publishing them to public search. They can also view quizzes they have created and edit them later.

### Quiz Discovery

Users with or without an account can access quizzes that they were linked or that are listed on public search.

### Individual Practice

Users can practice a quiz locally, taking it at their own pace and seeing what answers were correct or incorrect.

## Running

TOOT is designed as a general service that can be configured for instance deployment. *(We only worked with the flask debug runner for testing)*

### Instance Configuration

Instance configuration details can be set at `QuizSite/config.json`.  
The site name, description, and database provider can be configured. *(Only SQLite, used for the development instance, is implemented)*

#### Run debug instance

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 initialize.py
python3 -m flask --app QuizSite/main run --debug
```

## UI Design Reference

The [figma](https://www.figma.com/design/Ij1uOhgTbRjmuOuXg2gTSQ/TOOT?node-id=2-154&t=1cBO3dBv2NSg8OBK-0) designs were used as a development reference.

## File map

| Path | Purpose |
| --- | --- |
| `QuizSite/main.py`, `QuizSite/init.py` | App entry point & setup |
| `QuizSite/api/` | HTML api routes, bearer authentication, validation |
| `QuizSite/login.py`, `QuizSite/password.py` | Shared login and password helpers |
| `QuizSite/static/`, `QuizSite/templates/` | Files for served HTML and resources |
| `QuizSite/pages.py` | Logic for rendering and serving the site's pages |
| `QuizSite/data_user.py`, `QuizSite/data_quiz.py`, `QuizSite/data_question.py` | Model classes that provide the common access point to stored data |
| `QuizSite/database_provider.py` | Abstract class for a database provider implementing the required interface |
| `QuizSite/database_providers/sqlite.py` | Implementation of the development SQLite database |
| `docs/database-schema.txt` | Defines the general database design required to implement the project |
| `sql-def/users.sql`, `sql-def/quizes.sql` | Defines the tables for the development SQLite database |

## Testing

Most verification of this project was done manually, owing to the small number of pages and individual features.  
The unit tests (which are mostly LLM-generated) were mostly used as a regression test suite and do not offer full coverage.

### Unit Tests

```sh
python3 -m unittest discover -s tests -v
```
