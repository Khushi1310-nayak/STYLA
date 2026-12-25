import { NextResponse } from "next/server";

import { BackendError, backend, userAuthHeaders } from "@/lib/api";
import type { WardrobeScanDraft } from "@/lib/types";

const MAX_IMAGE_BYTES = 10 * 1024 * 1024;
const ALLOWED_TYPES = new Set(["image/jpeg", "image/png", "image/webp", "image/gif"]);

export async function POST(request: Request) {
  const form = await request.formData().catch(() => null);
  const userId = String(form?.get("user_id") ?? "studio");
  const file = form?.get("file");

  if (!(file instanceof File)) {
    return NextResponse.json({ error: "An image file is required" }, { status: 400 });
  }
  if (!ALLOWED_TYPES.has(file.type)) {
    return NextResponse.json(
      { error: "Upload a JPG, PNG, WebP or GIF image" },
      { status: 415 },
    );
  }
  if (file.size === 0) {
    return NextResponse.json({ error: "That file is empty" }, { status: 400 });
  }
  if (file.size > MAX_IMAGE_BYTES) {
    return NextResponse.json(
      { error: "Image is too large (max 10 MB)" },
      { status: 413 },
    );
  }

  const upstream = new FormData();
  upstream.append("file", file, file.name || "clothing.jpg");

  try {
    const draft = await backend<WardrobeScanDraft>(
      `/users/${encodeURIComponent(userId)}/wardrobe/scan`,
      { method: "POST", body: upstream, headers: userAuthHeaders(request) },
    );
    return NextResponse.json(draft);
  } catch (error) {
    const status = error instanceof BackendError ? error.status : 500;
    return NextResponse.json(
      {
        error:
          error instanceof Error
            ? error.message
            : "The atelier could not read that photo.",
      },
      { status },
    );
  }
}
