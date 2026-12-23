import type { Metadata } from "next";

import { Nav } from "@/components/Nav";
import { Studio } from "@/components/Studio";

export const metadata: Metadata = {
  title: "Studio - STYLA",
  description: "Style an outfit from your wardrobe with the STYLA agent team.",
};

export default function StudioPage() {
  return (
    <main>
      <Nav />
      <Studio />
    </main>
  );
}
