/* Static group-session screens for the team's UI reference. */
window.groupScreens = {
  lobby: () => `
    <a class="back" href="#library">← Quiz library</a>
    <h1>Get the group together.</h1>
    <p class="page-intro">Data structures, decoded · Group session</p>
    <div class="notice">Sample lobby. Participants and the room link below are illustrative; this screen does not create or join a live room.</div>
    <div class="detail-layout">
      <section class="panel" aria-labelledby="invite-heading">
        <h2 id="invite-heading">Invite your classmates</h2>
        <p>In the finished app, share a room link or enter a code to join.</p>
        <div class="room-code" aria-label="Example room code 482916">482916</div>
        <label class="form-field">Example share link
          <input readonly value="https://toot.example/join/482916" aria-label="Example share link, not a live room">
        </label>
        <div class="actions"><a class="button" href="#host">Preview start session →</a><a class="button secondary" href="#player">Preview player screen</a></div>
      </section>
      <section class="panel" aria-labelledby="participants-heading">
        <h2 id="participants-heading">Participants <span class="tag">4 sample players</span></h2>
        <div class="question-summary"><strong>Alex</strong> <span class="tag">Host</span></div>
        <div class="question-summary"><strong>Sam</strong> <span class="tag">Ready</span></div>
        <div class="question-summary"><strong>Jordan</strong> <span class="tag">Ready</span></div>
        <div class="question-summary"><strong>Taylor</strong> <span class="tag">Ready</span></div>
      </section>
    </div>`,
  host: () => `
    <a class="back" href="#lobby">← Sample lobby</a>
    <h1>Keep everyone in sync.</h1>
    <p class="page-intro">Host view · Data structures, decoded</p>
    <div class="notice">Sample active session. The timer, response count, scores, and session controls are static UI examples.</div>
    <div class="detail-layout">
      <section class="panel" aria-labelledby="host-question">
        <div class="progress-meta"><span>Question 1 of 8</span><strong>00:24 remaining · sample</strong></div>
        <div class="progress" aria-hidden="true"><span style="width:12.5%"></span></div>
        <h2 class="question-title" id="host-question">What is the time complexity of binary search on a sorted array?</h2>
        <div class="answer">A · O(n)</div><div class="answer">B · O(log n)</div><div class="answer">C · O(n²)</div><div class="answer">D · O(1)</div>
        <p><strong>3 of 4 responses received</strong> · sample state</p>
        <div class="actions"><a class="button secondary" href="#host">Pause · preview</a><a class="button secondary" href="#host">Skip · preview</a><a class="button" href="#review">End session preview →</a></div>
        <div class="actions"><a class="button text" href="#player">See player view →</a></div>
      </section>
      <section class="panel" aria-labelledby="scoreboard-heading">
        <h2 id="scoreboard-heading">Sample scoreboard</h2>
        <div class="table-wrap"><table><thead><tr><th scope="col">Player</th><th scope="col">Points</th></tr></thead><tbody><tr><td>Sam</td><td>300</td></tr><tr><td>Jordan</td><td>200</td></tr><tr><td>Taylor</td><td>200</td></tr><tr><td>Alex</td><td>100</td></tr></tbody></table></div>
        <p style="margin-top:18px">Use this view to discuss scoring, response visibility, and host controls with the team.</p>
      </section>
    </div>`,
  player: () => `
    <div class="practice">
      <a class="back" href="#lobby">← Sample lobby</a>
      <h1>Your turn, Sam.</h1>
      <p class="page-intro">Player view · Room 482916 · Sample nickname: Sam</p>
      <div class="notice">Sample player screen. Choose an answer to explore the UI; submitting opens the waiting-screen preview without sending a response.</div>
      <section class="panel" aria-labelledby="player-question">
        <div class="progress-meta"><span>Question 1 of 8</span><strong>00:24 · sample timer</strong></div>
        <div class="progress" aria-hidden="true"><span style="width:12.5%"></span></div>
        <h2 class="question-title" id="player-question">What is the time complexity of binary search on a sorted array?</h2>
        <div role="radiogroup" aria-labelledby="player-question">
          <label class="answer"><input type="radio" name="group-answer" value="a"> A · O(n)</label>
          <label class="answer"><input type="radio" name="group-answer" value="b"> B · O(log n)</label>
          <label class="answer"><input type="radio" name="group-answer" value="c"> C · O(n²)</label>
          <label class="answer"><input type="radio" name="group-answer" value="d"> D · O(1)</label>
        </div>
        <div class="actions"><a class="button" href="#waiting">Submit · preview →</a><a class="button secondary" href="#host">See host view</a></div>
      </section>
    </div>`
};
