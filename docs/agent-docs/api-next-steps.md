# Next API steps

## Implemented in this change

- Owner listing through GET /api/quizzes/mine, with identity from the bearer token.
- Public title/description search through GET /api/quizzes?q=...
- Search and My quizzes controls in the API demo.
- Both browser logout and API logout revoke stored authentication; browser logout
  requires a POST confirmation token. API authentication remains bearer-only.

## Authentication follow-up

These features are planned, not implemented by this PR:

1. Token expiry: add an expiry timestamp through the provider interface, set it
   at login, and reject expired tokens in both bearer and cookie lookups. Choose
   a session duration and migrate existing sessions to require login again.
   Test the expiry boundary using a controlled clock.
2. Login throttling: limit failed attempts by account and trusted client address,
   with a bounded time window and 429 responses. Use shared storage if running
   multiple workers; test independent accounts and recovery after the window.
3. Password reset: select an email sender and verification policy first. Return
   the same request response for known/unknown emails. Store only reset-token
   hashes with expiry, allow one use, and revoke active sessions after reset.
   Never return reset tokens through the public API. Test replay and expiry.

The main frontend still has GET routes that write quiz data. Convert those to
POST and add CSRF protection before public hosting. Coordinate with frontend PR
#35 rather than replacing that branch's login/signup work.

## Proposed game API contract for team discussion

No scoring or multiplayer API is implemented here. Confirm these proposals with
the player team before adding storage or endpoints:

- Practice: fetch the quiz using the existing read route; record a start using
  the existing practice-plays route. Decide whether scores stay local or persist.
- If scores persist, POST /api/quizzes/{id}/attempts would accept submitted answers,
  not a client-computed score. Define question IDs and quiz versioning first, then
  calculate scores on the server and determine whether guests can save results.
- Multiplayer: agree on host/player identity, lobby codes, join/start/answer/end
  transitions, reconnection, and polling versus WebSocket updates. Only the host
  should advance the game; each player should submit one answer per round.
- Define a player-safe quiz response that hides correct answers if the server is
  expected to validate competitive results. Current quiz JSON includes answers
  for the local practice/editor workflow.

Acceptance tests should cover unauthorized hosts, duplicate submissions,
late answers, disconnect/rejoin, and consistent scores across players.
