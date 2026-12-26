const API_URL = process.env.STYLA_API_URL ?? "http://127.0.0.1:8000";
const API_KEY = process.env.STYLA_API_KEY ?? "";

/** Forward the caller's Supabase user token (if any) to the backend. */
export function userAuthHeaders(request: Request): Record<string, string> | undefined {
  const authorization = request.headers.get("authorization");
  return authorization ? { Authorization: authorization } : undefined;
}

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
  // A signed-in user's token replaces the master key entirely, so the API
  // scopes the request to that user instead of acting as admin.
  if (!headers.has("Authorization")) {
    headers.set("X-API-Key", API_KEY);
  }

  // Render's free tier sleeps when idle; the first request after a nap can
  // 502 while it wakes (20s to several minutes). GETs are idempotent, so
  // retry them with growing pauses instead of surfacing the 502. Writes run
  // exactly once.
  const method = (init?.method ?? "GET").toUpperCase();
  const attempts = method === "GET" ? 4 : 1;
  for (let attempt = 1; ; attempt += 1) {
    try {
      response = await fetch(`${API_URL}${path}`, {
        ...init,
        headers,
        cache: "no-store",
      });
    } catch {
      if (attempt < attempts) {
        await new Promise((resolve) => setTimeout(resolve, attempt * 5000));
        continue;
      }
      throw new BackendError(
        "The atelier is unreachable - is the STYLA API running?",
        503,
      );
    }
    if ([502, 503, 504].includes(response.status) && attempt < attempts) {
      await new Promise((resolve) => setTimeout(resolve, attempt * 5000));
      continue;
    }
    break;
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
