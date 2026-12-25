import { NextResponse } from "next/server";

import { BackendError, backend, userAuthHeaders } from "@/lib/api";

export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  if (!body?.user_id || !Number.isInteger(body?.outfit_id)) {
    return NextResponse.json(
      { error: "user_id and outfit_id are required" },
      { status: 400 },
    );
  }
  if (body?.rating !== 1 && body?.rating !== -1) {
    return NextResponse.json(
      { error: "rating must be 1 (like) or -1 (dislike)" },
      { status: 422 },
    );
  }

  try {
    const result = await backend<{ feedback_id: number }>("/feedback", {
      method: "POST",
      headers: userAuthHeaders(request),
      body: JSON.stringify({
        user_id: body.user_id,
        outfit_id: body.outfit_id,
        rating: body.rating,
        comment: body.comment ?? "",
      }),
    });
    return NextResponse.json(result, { status: 201 });
  } catch (error) {
    const status = error instanceof BackendError ? error.status : 500;
    return NextResponse.json(
      { error: error instanceof Error ? error.message : "Unknown error" },
      { status },
    );
  }
}
