const loginForm = document.querySelector("#login-form");
loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const body = Object.fromEntries(new FormData(loginForm));
  const result = await api("/api/auth/login", "POST", body, false).catch((err) => {alert(err.message || "Invalid Email or Password"); return;});
  token = result.token;
  
  document.cookie = 'auth='+token+'; path=/';
  location.href = '/'
});
