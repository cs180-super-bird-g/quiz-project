# API continuous integration

GitHub Actions runs `.github/workflows/api.yml` for pull requests into master,
pushes to master and hshim023 branches, and manual dispatches after the workflow
is on the default branch. Python 3.11 and 3.12 each install requirements and run:

```sh
node --check QuizSite/static/auth_demo.js
node --check QuizSite/static/quiz_demo.js
python -m unittest discover -s tests -v
```

The suite covers account and quiz lifecycles, permissions, provider/model
boundaries, query visibility, and a real local HTTP login/quiz/logout flow.
Tests use temporary SQLite databases. Failed tests fail the job; verbose logs
are retained as downloadable artifacts for 14 days, including on failures.
Check both Python jobs on the PR before merging. This does not prove browser
rendering or multiplayer behavior.

## Deployment

This workflow implements CI only. No deployment host or environment has been
selected, so it does not deploy the application. CD needs a target, persistent
SQLite storage, production server configuration, and deployment credentials.
Add deployment after tests pass once those decisions are made.

## Remaining API work

See [next API steps](api-next-steps.md) for authentication and game API planning.
The account/quiz API demo is at /api-demo; /login is the main frontend login page.
