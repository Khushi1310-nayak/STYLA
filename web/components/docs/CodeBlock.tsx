"use client";

import { useState } from "react";

type Props = {
  code: string;
  language?: string;
};

export function CodeBlock({ code, language }: Props) {
  const [state, setState] = useState<"idle" | "copied" | "failed">("idle");

  async function copy() {
    try {
      await navigator.clipboard.writeText(code);
      setState("copied");
    } catch {
      try {
        const textarea = document.createElement("textarea");
        textarea.value = code;
        textarea.style.position = "fixed";
        textarea.style.opacity = "0";
        document.body.appendChild(textarea);
        textarea.select();
        setState(document.execCommand("copy") ? "copied" : "failed");
        textarea.remove();
      } catch {
        setState("failed");
      }
    }
    window.setTimeout(() => setState("idle"), 2000);
  }

  return (
    <div className="codeblock">
      <pre className="code">{code}</pre>
      <button type="button" className="codeblock__copy" onClick={copy}>
        {state === "copied" ? "Copied" : state === "failed" ? "Select manually" : "Copy"}
      </button>
      {language && <span className="codeblock__lang">{language}</span>}
    </div>
  );
}
