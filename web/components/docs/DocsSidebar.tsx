"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { DocsSearch } from "@/components/docs/DocsSearch";
import { DOC_NAV_GROUPS } from "@/lib/endpoints";

export function DocsSidebar() {
  const pathname = usePathname();

  return (
    <aside className="docs-side" aria-label="Documentation">
      <div className="docs-side__head">
        <span className="label">Docs</span>
        <span className="docs-side__version">v0.2</span>
      </div>

      <DocsSearch />

      {DOC_NAV_GROUPS.map((group) => (
        <div key={group.label} className="docs-side__group">
          <span className="label docs-side__grouplabel">{group.label}</span>
          {group.links.map((entry) => (
            <Link
              key={entry.href}
              href={entry.href}
              className={`docs-side__link${pathname === entry.href ? " is-active" : ""}`}
            >
              {entry.label}
            </Link>
          ))}
        </div>
      ))}

      <div className="docs-side__group">
        <span className="label docs-side__grouplabel">Elsewhere</span>
        <Link href="/studio" className="docs-side__link">
          Studio
        </Link>
        <a
          href="http://127.0.0.1:8000/docs"
          className="docs-side__link"
          target="_blank"
          rel="noreferrer"
        >
          Swagger UI ↗
        </a>
        <a
          href="https://github.com/Khushi1310-nayak/STYLA"
          className="docs-side__link"
          target="_blank"
          rel="noreferrer"
        >
          GitHub ↗
        </a>
      </div>
    </aside>
  );
}
