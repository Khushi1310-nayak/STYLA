import type { Metadata } from "next";

import { Docs } from "@/components/Docs";
import { Nav } from "@/components/Nav";

export const metadata: Metadata = {
  title: "Docs - STYLA",
  description: "STYLA API reference, live playground and API key management.",
};

export default function DocsPage() {
  return (
    <main>
      <Nav />
      <Docs />
    </main>
  );
}
