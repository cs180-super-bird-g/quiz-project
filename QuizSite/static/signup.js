const registerForm = document.querySelector("#register-form");
registerForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const body = Object.fromEntries(new FormData(registerForm));
  const result = await api("/api/auth/register", "POST", body, false);
  token = result.token;
  // TODO here: Handle the result of a rejected register.
  
  document.cookie = 'auth='+token+'; path=/';
  location.href = '/'
});
