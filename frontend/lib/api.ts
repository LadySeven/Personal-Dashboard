// Provides a shared browser-side client for requests to the Django API.
// Includes the session cookie and CSRF token needed for owner operations.

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api";

const SAFE_METHODS = new Set(["GET", "HEAD", "OPTIONS", "TRACE"]);

/** Read Django's CSRF token from the browser cookie, if one exists. */
function readCsrfToken(): string | null {
  if (typeof document === "undefined") {
    return null;
  }

  const cookiePrefix = "csrftoken=";
  const csrfCookie = document.cookie
    .split("; ")
    .find((cookie) => cookie.startsWith(cookiePrefix));

  return csrfCookie
    ? decodeURIComponent(csrfCookie.slice(cookiePrefix.length))
    : null;
}

/** Ask Django to set a CSRF cookie when the browser does not have one yet. */
async function getCsrfToken(): Promise<string> {
  const existingToken = readCsrfToken();

  if (existingToken) {
    return existingToken;
  }

  const response = await fetch(`${API_BASE_URL}/auth/csrf/`, {
    method: "GET",
    credentials: "include",
  });

  if (!response.ok) {
    throw new Error("Could not get a CSRF token from the API.");
  }

  const newToken = readCsrfToken();

  if (!newToken) {
    throw new Error("The API response did not set a CSRF cookie.");
  }

  return newToken;
}

/** Send a typed request to Django and return its JSON response. */
export async function apiFetch<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const method = (options.method ?? "GET").toUpperCase();
  const headers = new Headers(options.headers);

  headers.set("Accept", "application/json");

  if (options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  if (!SAFE_METHODS.has(method)) {
    headers.set("X-CSRFToken", await getCsrfToken());
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    method,
    headers,
    credentials: "include",
  });

  if (!response.ok) {
    let message = `API request failed with status ${response.status}.`;

    try {
      const errorBody: unknown = await response.json();

      if (
        errorBody !== null &&
        typeof errorBody === "object" &&
        "detail" in errorBody &&
        typeof errorBody.detail === "string"
      ) {
        message = errorBody.detail;
      }
    } catch {
      // Keep the status-based message if the response is not JSON.
    }

    throw new Error(message);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}