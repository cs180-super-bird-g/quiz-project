const loginForm = document.querySelector("#login-form");
loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const body = Object.fromEntries(new FormData(loginForm));
  const result = await api("/api/auth/login", "POST", body, false);
  token = result.token;
  // TODO here: Handle the result of a rejected login.
  
  document.cookie = 'auth='+token+'; path=/';
  location.href = '/'
});
