// Calls the Flask API with the CSRF token. Throws an Error with the server's message.
async function api(path, body) {
  const options = { headers: {} };
  if (body) {
    const { csrf_token } = await (await fetch("/api/csrf")).json();
    options.method = "POST";
    options.headers = { "Content-Type": "application/json", "X-CSRFToken": csrf_token };
    options.body = JSON.stringify(body);
  }
  const response = await fetch(path, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(data.message || "Something went wrong. Please try again.");
    error.status = response.status; // lets pages react to "not logged in"
    throw error;
  }
  return data;
}
