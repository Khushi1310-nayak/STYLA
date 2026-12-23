"use client";

import { useRouter } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";

import { SEARCH_INDEX } from "@/lib/docsSearch";

export function DocsSearch() {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);
  const boxRef = useRef<HTMLDivElement>(null);

  const results = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return [];
    return SEARCH_INDEX.filter((entry) =>
      `${entry.title} ${entry.page} ${entry.keywords}`.toLowerCase().includes(q),
    ).slice(0, 8);
  }, [query]);

  useEffect(() => {
    function onPointerDown(event: MouseEvent) {
      if (boxRef.current && !boxRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    }
    document.addEventListener("mousedown", onPointerDown);
    return () => document.removeEventListener("mousedown", onPointerDown);
  }, []);

  function go(href: string) {
    setOpen(false);
    setQuery("");
    router.push(href);
  }

  return (
    <div className="docs-search" ref={boxRef}>
      <input
        type="search"
        placeholder="Search docs…"
        aria-label="Search documentation"
        value={query}
        onChange={(event) => {
          setQuery(event.target.value);
          setOpen(true);
        }}
        onFocus={() => setOpen(true)}
        onKeyDown={(event) => {
          if (event.key === "Enter" && results[0]) go(results[0].href);
          if (event.key === "Escape") {
            setQuery("");
            setOpen(false);
          }
        }}
      />
      {open && query.trim() && (
        <ul className="docs-search__results">
          {results.length === 0 && (
            <li className="docs-search__empty">No matches for “{query.trim()}”.</li>
          )}
          {results.map((entry) => (
            <li key={entry.href + entry.title}>
              <button type="button" onClick={() => go(entry.href)}>
                <span>{entry.title}</span>
                <span className="docs-search__page">{entry.page}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
