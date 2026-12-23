import { NextResponse } from "next/server";

/**
 * Playground proxy: forwards a request to the STYLA API using the *user's*
 * generated key, restricted to an explicit endpoint whitelist.
 */
const API_URL = process.env.STYLA_API_URL ?? "http://127.0.0.1:8000";

const ALLOWED: { method: string; pattern: RegExp }[] = [
  { method: "GET", pattern: /^\/health$/ },
  { method: "GET", pattern: /^\/users\/[^/]+\/wardrobe$/ },
  { method: "POST", pattern: /^\/users\/[^/]+\/wardrobe$/ },
  { method: "DELETE", pattern: /^\/users\/[^/]+\/wardrobe\/[^/]+$/ },
  { method: "PUT", pattern: /^\/users\/[^/]+\/profile$/ },
  { method: "POST", pattern: /^\/stylize$/ },
  { method: "GET", pattern: /^\/users\/[^/]+\/history$/ },
  { method: "POST", pattern: /^\/feedback$/ },
];

export async function POST(request: Request) {
  const key = request.headers.get("X-Playground-Key");
  if (!key) {
    return NextResponse.json({ error: "Generate an API key first" }, { status: 401 });
  }

  const payload = await request.json().catch(() => null);
  if (!payload?.method || !payload?.path) {
    return NextResponse.json({ error: "method and path are required" }, { status: 400 });
  }

  const method = String(payload.method).toUpperCase();
  const path = String(payload.path);
  const allowed = ALLOWED.some(
    (entry) => entry.method === method && entry.pattern.test(path),
  );
  if (!allowed) {
    return NextResponse.json(
      { error: `Not available in the playground: ${method} ${path}` },
      { status: 400 },
    );
  }

  let response: Response;
  try {
    response = await fetch(`${API_URL}${path}`, {
      method,
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": key,
      },
      body:
        method === "GET" || method === "DELETE"
          ? undefined
          : JSON.stringify(payload.body ?? {}),
      cache: "no-store",
    });
  } catch {
    return NextResponse.json(
      { error: "The atelier is unreachable - is the STYLA API running?" },
      { status: 503 },
    );
  }

  const text = await response.text();
  let body: unknown = text;
  try {
    body = text ? JSON.parse(text) : null;
  } catch {
    // keep the raw text
  }
  return NextResponse.json({ status: response.status, body });
}
