# TOOT — Team 8 reference prototype

A simple set of click-through UI references for planning **Tool of Open Testing**, based on the CS180 Team 8 proposal. Saved on branch `design/toot-reference`.

## Open the reference

For separate pages, open `reference-pages/index.html`. It links to 28 screen references covering the basic flows. Share `toot-ui-pages.zip`; teammates can unzip it and open `index.html` without setup. Keep the extracted folder together.

The pages cover search and empty states, all three practice question types, review/feedback, creating/editing/publishing quizzes, host and player lobbies, pause and results, accounts/settings/sign-out, and admin management.

For the original single-file version:

Open `reference-ui.html` directly in a browser. It includes its CSS and JavaScript, so you can share that single file with teammates without installing anything.

All content is sample data. The screens illustrate layout and navigation only: there is no persistence, authentication, or real multiplayer functionality.

## Optional Flask preview

From this repository:

```sh
python3 -m pip install -r requirements.txt
cd QuizSite
python3 -m flask --app main run --port 5180
```

Open [http://127.0.0.1:5180](http://127.0.0.1:5180).

## What you can explore

- Browse a sample quiz library.
- Click through quiz creation/editing and account mock screens.
- Explore solo practice, answer review, reshuffling, and feedback timing options.
- Preview a host lobby, scoreboard, timer, and response count alongside the player view.
- Use the screen guide to compare flows with the team.

These are visual mockups of the proposal and the team's sketch; account controls, timers, response counts, and results use illustrative states.

Use these references to agree on the screens and flow before implementing the system. Any apparent quiz creation, scoring, or hosting is illustrative and does not save data or create a live session.

## Discuss with the team

Use the proposal as the source of truth for final scope and these screens to discuss the quiz-authoring, practice, and hosted-session flows.

1. Agree on the library, authoring, practice, and host/join screens.
2. Identify the information each screen needs and sketch the data model.
3. Choose the smallest initial implementation flow and divide the work.

To regenerate both formats and the ZIP after editing the templates or assets, run `python3 scripts/export_reference.py`.
