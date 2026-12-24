import { NextResponse } from "next/server";

const API_URL = process.env.STYLA_API_URL ?? "http://127.0.0.1:8000";
const API_KEY = process.env.STYLA_API_KEY ?? "";
const SAFE_FILENAME = /^[A-Za-z0-9._-]+$/;

export async function GET(
  _request: Request,
  { params }: { params: Promise<{ filename: string }> },
) {
  const { filename } = await params;
  if (!filename || !SAFE_FILENAME.test(filename) || filename.includes("..")) {
    return new NextResponse("Not found", { status: 404 });
  }

  let upstream: Response;
  try {
    upstream = await fetch(`${API_URL}/media/${encodeURIComponent(filename)}`, {
      headers: { "X-API-Key": API_KEY },
      cache: "no-store",
    });
  } catch {
    return new NextResponse("Atelier unreachable", { status: 503 });
  }

  if (!upstream.ok || !upstream.body) {
    return new NextResponse("Not found", { status: upstream.status || 404 });
  }

  return new NextResponse(upstream.body, {
    headers: {
      "Content-Type": upstream.headers.get("content-type") ?? "image/jpeg",
      "Cache-Control": "public, max-age=31536000, immutable",
    },
  });
}
