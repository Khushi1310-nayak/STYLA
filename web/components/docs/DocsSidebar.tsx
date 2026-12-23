"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

import { DOC_NAV } from "@/lib/endpoints";

export function DocsSidebar() {
  const pathname = usePathname();

  return (
    <aside className="docs-side" aria-label="Documentation">
      <div className="docs-side__head">
        <span className="label">Docs</span>
        <span className="docs-side__version">v0.2</span>
      </div>
      <nav className="docs-side__group">
        {DOC_NAV.map((entry) => (
          <Link
            key={entry.href}
            href={entry.href}
            className={`docs-side__link${pathname === entry.href ? " is-active" : ""}`}
          >
            {entry.label}
          </Link>
        ))}
      </nav>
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
