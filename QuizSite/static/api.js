async function api(path, method = "GET", body, authenticated = true) {
  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (authenticated && token) headers.Authorization = `Bearer ${token}`;

  const response = await fetch(path, {
    method,
    headers,
    credentials: "omit",
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) {
    // Wrong current passwords also return 401, but do not invalidate the session.
    if (response.status === 401 && data.error === "Invalid or missing token") {
      // clearSession();
    }
    throw new Error(data.error || "Request failed");
  }
  return data;
}
