import type { ReactNode } from "react";

import { Nav } from "@/components/Nav";
import { DocsSidebar } from "@/components/docs/DocsSidebar";

export default function DocsLayout({ children }: { children: ReactNode }) {
  return (
    <main>
      <Nav />
      <div className="docshell">
        <DocsSidebar />
        <div className="doccontent">{children}</div>
      </div>
    </main>
  );
}
