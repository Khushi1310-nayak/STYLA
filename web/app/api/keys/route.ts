import { NextResponse } from "next/server";

import { BackendError, backend } from "@/lib/api";

function errorResponse(error: unknown) {
  const status = error instanceof BackendError ? error.status : 500;
  return NextResponse.json(
    { error: error instanceof Error ? error.message : "Unknown error" },
    { status },
  );
}

export async function GET() {
  try {
    const keys = await backend<Record<string, unknown>[]>("/keys");
    return NextResponse.json(keys);
  } catch (error) {
    return errorResponse(error);
  }
}

export async function POST(request: Request) {
  const payload = await request.json().catch(() => ({}));
  try {
    const created = await backend<Record<string, unknown>>("/keys", {
      method: "POST",
      body: JSON.stringify({
        name: payload?.name ?? "playground",
        user_id: payload?.user_id ?? null,
      }),
    });
    return NextResponse.json(created, { status: 201 });
  } catch (error) {
    return errorResponse(error);
  }
}
