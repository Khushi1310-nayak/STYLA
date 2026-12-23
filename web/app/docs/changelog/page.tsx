import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Changelog - STYLA",
  description: "What changed in the STYLA API, web app, MCP server and skill.",
};

type Entry = {
  version: string;
  date: string;
  status: "current" | "previous";
  changes: string[];
};

const ENTRIES: Entry[] = [
  {
    version: "0.2",
    date: "2026-12-23",
    status: "current",
    changes: [
      "Developer docs site: Overview, API reference, Data model, Playground, MCP server, Deploy, Changelog.",
      "Self-serve API keys: hashed at rest, master-only management, revoke deletes them immediately.",
      "MCP server now exposes all eight tools (wardrobe add/list/remove, photo scan, profile, styling, history, feedback).",
      "Web studio: editorial UI with season chips, temperature, optional live weather, wardrobe management and ranked outfit cards.",
      "Feedback loop: likes and dislikes are summarized into later evaluations; evaluation harness with a golden set and an optional LLM judge.",
      "Hugging Face and Mistral providers removed - Gemini, Groq and OpenRouter remain.",
      "STYLA agent skill published on Agensi.",
    ],
  },
  {
    version: "0.1",
    date: "2026-12-20",
    status: "previous",
    changes: [
      "The Kaggle capstone notebook refactored into a Python package (models, memory, agents, orchestrator, ranking).",
      "LLM-powered agents with markdown prompts, structured JSON and deterministic fallbacks.",
      "Multi-provider LLM client with automatic fallback and a circuit breaker.",
      "FastAPI backend with wardrobe, profile, styling, history and feedback endpoints; SQLite and Supabase storage.",
      "Wardrobe photo vision tagging.",
      "Test suite: 48+ offline tests plus a live Supabase integration test.",
    ],
  },
];

export default function ChangelogPage() {
  return (
    <article className="docpage">
      <header className="docpage__head">
        <p className="label">Ship it</p>
        <h1 className="display docpage__title">
          Changelog<span>.</span>
        </h1>
        <p className="docpage__lead">
          What changed, newest first. The API follows a simple rule: additive changes bump
          the minor version, breaking changes get a new major.
        </p>
      </header>

      <div className="changelog">
        {ENTRIES.map((entry) => (
          <section key={entry.version} className="changelog__entry">
            <header className="changelog__head">
              <h2 className="display changelog__version">v{entry.version}</h2>
              <span className={`changelog__status${entry.status === "current" ? " is-current" : ""}`}>
                {entry.status === "current" ? "current" : "previous"}
              </span>
              <time className="changelog__date">{entry.date}</time>
            </header>
            <ul className="changelog__list">
              {entry.changes.map((change) => (
                <li key={change}>{change}</li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </article>
  );
}
