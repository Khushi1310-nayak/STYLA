"use client";

import { useState } from "react";

import { CodeBlock } from "@/components/docs/CodeBlock";

type Snippet = { label: string; code: string; language?: string };

export function CodeTabs({ snippets }: { snippets: Snippet[] }) {
  const [active, setActive] = useState(0);
  const snippet = snippets[active];

  return (
    <div className="codetabs">
      <div className="codetabs__bar" role="tablist" aria-label="Language">
        {snippets.map((entry, index) => (
          <button
            key={entry.label}
            type="button"
            role="tab"
            aria-selected={index === active}
            className={`codetabs__tab${index === active ? " is-active" : ""}`}
            onClick={() => setActive(index)}
          >
            {entry.label}
          </button>
        ))}
      </div>
      <CodeBlock code={snippet.code} language={snippet.language} />
    </div>
  );
}
