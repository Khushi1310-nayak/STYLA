import { NextResponse } from "next/server";

import { BackendError, backend, userAuthHeaders } from "@/lib/api";
import type { UserProfile } from "@/lib/types";

function errorResponse(error: unknown) {
  const status = error instanceof BackendError ? error.status : 500;
  return NextResponse.json(
    { error: error instanceof Error ? error.message : "Unknown error" },
    { status },
  );
}

export async function GET(request: Request) {
  const userId = new URL(request.url).searchParams.get("user_id") ?? "studio";
  try {
    const profile = await backend<UserProfile>(
      `/users/${encodeURIComponent(userId)}/profile`,
      { headers: userAuthHeaders(request) },
    );
    return NextResponse.json(profile);
  } catch (error) {
    return errorResponse(error);
  }
}

export async function PUT(request: Request) {
  const body = await request.json().catch(() => null);
  const userId = body?.user_id ?? "studio";
  try {
    const profile = await backend<UserProfile>(
      `/users/${encodeURIComponent(userId)}/profile`,
      {
        method: "PUT",
        headers: userAuthHeaders(request),
        body: JSON.stringify({
          preferred_colors: body?.preferred_colors ?? null,
          disliked_items: body?.disliked_items ?? null,
          body_shape: body?.body_shape ?? null,
        }),
      },
    );
    return NextResponse.json(profile);
  } catch (error) {
    return errorResponse(error);
  }
}
