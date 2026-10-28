todo

## Login implementation

Account registration and login use Andrew's `QuizSite/login.py` and
`QuizSite/password.py` helpers, adapted to the existing SQLite connection.
The API handles validation, transactions, JSON responses, and bearer tokens.
New passwords use bcrypt; existing scrypt hashes remain valid and change to
bcrypt when the password is edited. New passwords must fit within bcrypt's
72-byte UTF-8 limit. No database reset is needed.

Install dependencies and run the API tests from the repository root:

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```
