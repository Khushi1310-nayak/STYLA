const API_URL = process.env.STYLA_API_URL ?? "http://127.0.0.1:8000";
const API_KEY = process.env.STYLA_API_KEY ?? "";

export class BackendError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
  }
}

/** Server-side fetch to the STYLA FastAPI backend (never exposed to the browser). */
export async function backend<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  const isFormData =
    typeof FormData !== "undefined" && init?.body instanceof FormData;
  const headers = new Headers(init?.headers);
  if (!isFormData && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  headers.set("X-API-Key", API_KEY);
  try {
    response = await fetch(`${API_URL}${path}`, {
      ...init,
      headers,
      cache: "no-store",
    });
  } catch {
    throw new BackendError(
      "The atelier is unreachable - is the STYLA API running?",
      503,
    );
  }

  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      if (body?.detail) {
        detail = typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
      }
    } catch {
      // keep the default message
    }
    throw new BackendError(detail, response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }
  return response.json() as Promise<T>;
}
