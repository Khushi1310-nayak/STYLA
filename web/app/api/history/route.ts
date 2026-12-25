import { NextResponse } from "next/server";

import { BackendError, backend, userAuthHeaders } from "@/lib/api";
import type { HistoryEntry } from "@/lib/types";

export async function GET(request: Request) {
  const params = new URL(request.url).searchParams;
  const userId = params.get("user_id") ?? "studio";
  const limit = Math.min(100, Math.max(1, Number(params.get("limit") ?? 10) || 10));

  try {
    const history = await backend<HistoryEntry[]>(
      `/users/${encodeURIComponent(userId)}/history?limit=${limit}`,
      { headers: userAuthHeaders(request) },
    );
    return NextResponse.json(history);
  } catch (error) {
    const status = error instanceof BackendError ? error.status : 500;
    return NextResponse.json(
      { error: error instanceof Error ? error.message : "Unknown error" },
      { status },
    );
  }
}
