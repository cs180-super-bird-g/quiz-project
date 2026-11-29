// Small reference client: all account operations go through the JSON API.
// sessionStorage keeps the bearer token for this tab, including reloads.
// No login cookie is set or used. Passwords are never saved in browser storage.
const tokenKey = "quiz-demo-token";
let token = sessionStorage.getItem(tokenKey);
let user = null;

const status = document.querySelector("#status");
const loginForm = document.querySelector("#login-form");
const editForm = document.querySelector("#edit-form");

function show(view) {
  for (const name of ["login", "account", "edit", "quizzes"]) {
    document.querySelector(`#${name}-view`).hidden = name !== view;
  }
  if (view !== "edit") editForm.reset();
  if (view !== "login") loginForm.reset();
}

function clearSession() {
  token = null;
  user = null;
  sessionStorage.removeItem(tokenKey);
  clearQuizDemo();
  document.querySelector("#user-debug").textContent = "";
  loginForm.reset();
  editForm.reset();
  show("login");
}

function showAccount(profile) {
  user = profile;
  // Display only the owner's profile returned by the API, never the login token.
  document.querySelector("#user-debug").textContent = JSON.stringify(user, null, 2);
  show("account");
}

async function api(path, method = "GET", body, authenticated = true) {
  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (authenticated && token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(path, {
    method,
    headers,
    credentials: "same-origin",
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) {
    // Wrong current passwords also return 401, but do not invalidate the session.
    if (response.status === 401 && data.error === "Invalid or missing token") {
      clearSession();
    }
    throw new Error(data.error || "Request failed");
  }
  return data;
}

async function run(button, action) {
  button.disabled = true;
  status.textContent = "";
  try {
    await action();
  } catch (error) {
    status.textContent = error.message;
  } finally {
    button.disabled = false;
  }
}

loginForm.addEventListener("submit", (event) => {
  event.preventDefault();
  run(event.submitter, async () => {
    const body = Object.fromEntries(new FormData(loginForm));
    const result = await api("/api/auth/login", "POST", body, false);
    token = result.token;
    sessionStorage.setItem(tokenKey, token);
    showAccount(result.user);
  });
});

document.querySelector("#edit-button").addEventListener("click", () => {
  status.textContent = "";
  editForm.elements.name.value = user.name;
  editForm.elements.email.value = user.email;
  show("edit");
});

document.querySelector("#back-button").addEventListener("click", () => {
  status.textContent = "";
  show("account");
});

editForm.addEventListener("submit", (event) => {
  event.preventDefault();
  run(event.submitter, async () => {
    const body = Object.fromEntries(new FormData(editForm));
    if (!body.password) delete body.password;
    const profile = await api("/api/auth/me", "PATCH", body);
    if (body.password) {
      // A password change revokes the token. Login again with the new password.
      clearSession();
      loginForm.elements.email.value = profile.email;
      status.textContent = "Password updated. Log in again.";
    } else {
      showAccount(profile);
      status.textContent = "Saved.";
    }
  });
});

document.querySelector("#logout-button").addEventListener("click", (event) => {
  run(event.currentTarget, async () => {
    // Revoke the server token before removing the local copy.
    await api("/api/auth/logout", "POST");
    clearSession();
  });
});

// Validate a saved token with the server rather than trusting cached user data.
if (token) {
  show("none");
  api("/api/auth/me")
    .then(showAccount)
    .catch((error) => {
      show("login");
      status.textContent = error.message;
    });
}
