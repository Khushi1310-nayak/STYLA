import { NextResponse } from "next/server";

import { BackendError, backend, userAuthHeaders } from "@/lib/api";
import type { StylizeResponse } from "@/lib/types";

export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  if (!body?.user_id) {
    return NextResponse.json({ error: "user_id is required" }, { status: 400 });
  }

  try {
    const result = await backend<StylizeResponse>("/stylize", {
      method: "POST",
      headers: userAuthHeaders(request),
      body: JSON.stringify({
        user_id: body.user_id,
        event_type: body.event_type ?? "casual",
        temp_c: body.temp_c ?? 22,
        location: body.location || undefined,
      }),
    });
    return NextResponse.json(result);
  } catch (error) {
    const status = error instanceof BackendError ? error.status : 500;
    return NextResponse.json(
      { error: error instanceof Error ? error.message : "Unknown error" },
      { status },
    );
  }
}
