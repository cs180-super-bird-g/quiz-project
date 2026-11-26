const registerForm = document.querySelector("#register-form");
registerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const body = Object.fromEntries(new FormData(registerForm));
  const result = await api("/api/auth/register", "POST", body, false).catch((err) => {alert(err.message || "Invalid Email / Username / Password"); return;});
  token = result.token;
  
  document.cookie = 'auth='+token+'; path=/';
  location.href = '/'
});
