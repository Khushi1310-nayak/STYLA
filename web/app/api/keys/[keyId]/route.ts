import { NextResponse } from "next/server";

import { BackendError, backend } from "@/lib/api";

export async function DELETE(
  _request: Request,
  { params }: { params: Promise<{ keyId: string }> },
) {
  const { keyId } = await params;
  try {
    await backend<void>(`/keys/${encodeURIComponent(keyId)}`, { method: "DELETE" });
    return new NextResponse(null, { status: 204 });
  } catch (error) {
    const status = error instanceof BackendError ? error.status : 500;
    return NextResponse.json(
      { error: error instanceof Error ? error.message : "Unknown error" },
      { status },
    );
  }
}
