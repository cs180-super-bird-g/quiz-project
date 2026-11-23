// Uses api(), run(), user, and token from auth_demo.js: one shared login session.
const quizForm = document.querySelector("#quiz-form");
const loadForm = document.querySelector("#quiz-load-form");
const quizDebug = document.querySelector("#quiz-debug");
let loadedQuiz = null;
let listMode = "public";

function quizAccess() {
  document.querySelector("#quiz-mine").disabled = !user;
  const ownsQuiz = user && loadedQuiz && user.id === loadedQuiz.owner_id;
  document.querySelector("#quiz-session").textContent = user
    ? `Logged in as ${user.name}` : "Logged out: public and unlisted quizzes are readable.";
  document.querySelector("#quiz-fields").disabled = loadedQuiz ? !ownsQuiz : !user;
  document.querySelector("#quiz-new").disabled = !user;
  document.querySelector("#quiz-actions").hidden = !loadedQuiz;
  document.querySelector("#quiz-delete").hidden = !ownsQuiz;
}

function clearQuizDemo(clearList = true) {
  loadedQuiz = null;
  quizForm.reset();
  loadForm.reset();
  quizDebug.textContent = "";
  if (clearList) {
    listMode = "public";
    document.querySelector("#quiz-search-form").reset();
    document.querySelector("#quiz-list").replaceChildren();
  }
  document.querySelector("#quiz-editor-title").textContent = "Create quiz";
  document.querySelector("#quiz-save").textContent = "Create quiz";
  quizAccess();
}

function displayQuiz(quiz) {
  loadedQuiz = quiz;
  loadForm.elements.quiz_id.value = quiz.quiz_id;
  quizForm.elements.title.value = quiz.title;
  quizForm.elements.description.value = quiz.description;
  quizForm.elements.visibility.value = quiz.visibility;
  quizForm.elements.questions.value = JSON.stringify(quiz.questions, null, 2);
  document.querySelector("#quiz-editor-title").textContent = `Quiz ${quiz.quiz_id}`;
  document.querySelector("#quiz-save").textContent = "Save quiz";
  quizDebug.textContent = JSON.stringify(quiz, null, 2);
  quizAccess();
}

async function loadQuiz(id) {
  // Clear the previous selection before a failed load can leave stale edit controls.
  clearQuizDemo(false);
  displayQuiz(await api(`/api/quizzes/${id}`));
}

async function listQuizzes() {
  const query = document.querySelector("#quiz-search-form").elements.q.value.trim();
  const path = listMode === "mine" ? "/api/quizzes/mine"
    : `/api/quizzes?q=${encodeURIComponent(query)}`;
  const quizzes = await api(path, "GET", undefined, listMode === "mine");
  const list = document.querySelector("#quiz-list");
  list.replaceChildren();
  for (const quiz of quizzes) {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = `${quiz.quiz_id}: ${quiz.title}`;
    button.addEventListener("click", () => run(button, () => loadQuiz(quiz.quiz_id)));
    item.append(button);
    list.append(item);
  }
  if (!quizzes.length) list.textContent = "No matching quizzes.";
}

for (const id of ["quizzes-button", "visitor-quizzes-button"]) {
  document.getElementById(id).addEventListener("click", (event) => {
    run(event.currentTarget, async () => {
      clearQuizDemo();
      show("quizzes");
      await listQuizzes();
    });
  });
}

document.querySelector("#quiz-back").addEventListener("click", () => {
  clearQuizDemo();
  status.textContent = "";
  show(user ? "account" : "login");
});
document.querySelector("#quiz-refresh").addEventListener("click", (event) => {
  listMode = "public";
  run(event.currentTarget, listQuizzes);
});
document.querySelector("#quiz-mine").addEventListener("click", (event) => {
  listMode = "mine";
  run(event.currentTarget, listQuizzes);
});
document.querySelector("#quiz-search-form").addEventListener("submit", (event) => {
  event.preventDefault();
  listMode = "public";
  run(event.submitter, listQuizzes);
});
document.querySelector("#quiz-new").addEventListener("click", () => {
  clearQuizDemo();
  status.textContent = "";
});
loadForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const id = loadForm.elements.quiz_id.value;
  run(event.submitter, () => loadQuiz(id));
});

quizForm.addEventListener("submit", (event) => {
  event.preventDefault();
  run(event.submitter, async () => {
    const body = Object.fromEntries(new FormData(quizForm));
    body.visibility = Number(body.visibility);
    try {
      body.questions = JSON.parse(body.questions);
    } catch {
      throw new Error("Questions must be valid JSON.");
    }
    if (!Array.isArray(body.questions)) throw new Error("Questions must be a JSON array.");
    const path = loadedQuiz ? `/api/quizzes/${loadedQuiz.quiz_id}` : "/api/quizzes";
    const result = await api(path, loadedQuiz ? "PATCH" : "POST", body);
    displayQuiz(result);
    status.textContent = "Quiz saved.";
  });
});

document.querySelector("#quiz-delete").addEventListener("click", (event) => {
  if (!loadedQuiz || !confirm(`Delete quiz ${loadedQuiz.quiz_id}?`)) return;
  run(event.currentTarget, async () => {
    await api(`/api/quizzes/${loadedQuiz.quiz_id}`, "DELETE");
    clearQuizDemo();
    status.textContent = "Quiz deleted.";
    await listQuizzes();
  });
});

for (const [id, endpoint] of [["quiz-view", "views"], ["quiz-practice", "practice-plays"]]) {
  document.getElementById(id).addEventListener("click", (event) => {
    run(event.currentTarget, async () => {
      // One click records one event. Never retry a counter POST automatically.
      const counters = await api(`/api/quizzes/${loadedQuiz.quiz_id}/${endpoint}`, "POST");
      loadedQuiz = {...loadedQuiz, ...counters};
      quizDebug.textContent = JSON.stringify(counters, null, 2);
    });
  });
}
