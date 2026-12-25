import { NextResponse } from "next/server";

import { BackendError, backend, userAuthHeaders } from "@/lib/api";
import type { WardrobeItem } from "@/lib/types";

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
    const items = await backend<WardrobeItem[]>(
      `/users/${encodeURIComponent(userId)}/wardrobe`,
      { headers: userAuthHeaders(request) },
    );
    return NextResponse.json(items);
  } catch (error) {
    return errorResponse(error);
  }
}

export async function POST(request: Request) {
  const body = await request.json().catch(() => null);
  if (!body?.user_id || !body?.item) {
    return NextResponse.json({ error: "user_id and item are required" }, { status: 400 });
  }
  try {
    const item = await backend<WardrobeItem>(
      `/users/${encodeURIComponent(body.user_id)}/wardrobe`,
      {
        method: "POST",
        body: JSON.stringify(body.item),
        headers: userAuthHeaders(request),
      },
    );
    return NextResponse.json(item, { status: 201 });
  } catch (error) {
    return errorResponse(error);
  }
}

export async function DELETE(request: Request) {
  const params = new URL(request.url).searchParams;
  const userId = params.get("user_id");
  const itemId = params.get("item_id");
  if (!userId || !itemId) {
    return NextResponse.json(
      { error: "user_id and item_id are required" },
      { status: 400 },
    );
  }
  try {
    await backend<void>(
      `/users/${encodeURIComponent(userId)}/wardrobe/${encodeURIComponent(itemId)}`,
      { method: "DELETE", headers: userAuthHeaders(request) },
    );
    return new NextResponse(null, { status: 204 });
  } catch (error) {
    return errorResponse(error);
  }
}
