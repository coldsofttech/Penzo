// Calls to Python. Cornea serves the page and the API from one address, so paths are relative and
// its session cookie is sent automatically. The family token is kept in memory only.

let token = null;
let onLoggedOut = () => {};

/** @param {string | null} value */
export const setToken = (value) => {
  token = value;
};

/** @param {() => void} listener Called when the server no longer has the family logged in. */
export const setLoggedOutListener = (listener) => {
  onLoggedOut = listener;
};

/**
 * @param {string} path
 * @param {string} [method]
 * @param {object} [body]
 */
export async function request(path, method = 'GET', body) {
  const headers = { 'Content-Type': 'application/json' };
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(path, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (response.status === 204) return null;
  const answer = await response.json();
  if (!response.ok) {
    // Only a missing family session asks for Bearer; a wrong password does not sign the user out.
    if (response.status === 401 && response.headers?.get('WWW-Authenticate') === 'Bearer') {
      onLoggedOut();
    }
    const message = answer.detail || answer.error || `Request failed (${response.status})`;
    throw Object.assign(new Error(message), { status: response.status });
  }
  return answer;
}

/** Return to the signed-out screen, when what was just done ended this session. */
export const endSession = () => {
  token = null;
  onLoggedOut();
};
