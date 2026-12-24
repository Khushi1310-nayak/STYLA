import type { Metadata } from "next";
import Link from "next/link";

import { CodeBlock } from "@/components/docs/CodeBlock";
import { CodeTabs } from "@/components/docs/CodeTabs";

export const metadata: Metadata = {
  title: "Docs - STYLA",
  description: "STYLA API documentation: quickstart, authentication, errors and the MCP server.",
};

const FIRST_REQUEST = `curl http://127.0.0.1:8000/health`;

const ADD_ITEM = `curl -X POST http://127.0.0.1:8000/users/demo/wardrobe \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: sty_your_key" \\
  -d '{"label": "White T-shirt", "category": "top", "color": "white", "formality": 1}'`;

const STYLIZE = `curl -X POST http://127.0.0.1:8000/stylize \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: sty_your_key" \\
  -d '{"user_id": "demo", "event_type": "date", "temp_c": 18}'`;

const STYLIZE_PYTHON = `import requests

response = requests.post(
    "http://127.0.0.1:8000/stylize",
    headers={"X-API-Key": "sty_your_key"},
    json={"user_id": "demo", "event_type": "date", "temp_c": 18},
)
response.raise_for_status()

for look in response.json()["final_recommendations"]:
    print(look["desc"], "-", look["rationale"])`;

const STYLIZE_JS = `const response = await fetch("http://127.0.0.1:8000/stylize", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "X-API-Key": "sty_your_key",
  },
  body: JSON.stringify({ user_id: "demo", event_type: "date", temp_c: 18 }),
});
if (!response.ok) throw new Error(await response.text());

const { final_recommendations } = await response.json();
for (const look of final_recommendations) {
  console.log(look.desc, "-", look.rationale);
}`;

const ERROR_EXAMPLE = `{
  "detail": "Wardrobe is empty - add items with POST /users/{user_id}/wardrobe first"
}`;

export default function DocsOverviewPage() {
  return (
    <article className="docpage">
      <header className="docpage__head">
        <p className="label">Developer docs</p>
        <h1 className="display docpage__title">
          STYLA API<span>.</span>
        </h1>
        <p className="docpage__lead">
          The STYLA API styles outfits, stores wardrobes and remembers feedback. It is a
          FastAPI service backed by SQLite or Supabase, and it speaks plain JSON over HTTP.
        </p>
      </header>

      <div className="prose">
        <h2>Base URL</h2>
        <p>When you run the API locally it listens on port 8000:</p>
        <CodeBlock code="http://127.0.0.1:8000" />
        <p>
          Interactive OpenAPI docs (Swagger) live at{" "}
          <a href="http://127.0.0.1:8000/docs" target="_blank" rel="noreferrer">
            /docs on the API
          </a>
          .
        </p>

        <h2>Authentication</h2>
        <p>
          Every endpoint except <code>/health</code> expects a key in the{" "}
          <code>X-API-Key</code> header. There are two kinds:
        </p>
        <ul>
          <li>
            <strong>Master key</strong> - the <code>STYLA_API_KEY</code> from{" "}
            <code>.env</code>. Full access, including creating and deleting keys. Keep it
            on the server.
          </li>
          <li>
            <strong>Generated keys</strong> (<code>sty_...</code>) - created from the{" "}
            <Link href="/docs/playground">Playground</Link>. When a master key creates one
            with a <code>user_id</code>, the key can only touch that user&apos;s wardrobe,
            profile, history and feedback. Key management stays master-only.
          </li>
          <li>
            <strong>Supabase user tokens</strong> - a signed-in user&apos;s access token
            works too: send it as <code>Authorization: Bearer ...</code> and it only ever
            sees its own data. New projects verify automatically via JWKS; legacy HS256
            projects set <code>SUPABASE_JWT_SECRET</code>.
          </li>
        </ul>
        <CodeBlock code={`X-API-Key: sty_your_key`} />
        <p>
          Requests are rate limited per key (or per IP for unauthenticated calls) -{" "}
          <code>RATE_LIMIT_PER_MINUTE</code> defaults to 120 and exceeded calls get a{" "}
          <code>429</code> with a <code>Retry-After</code> header.
        </p>

        <h2>Quickstart</h2>
        <h3>1. Check that the API is up</h3>
        <CodeBlock code={FIRST_REQUEST} language="bash" />
        <h3>2. Add something to a wardrobe</h3>
        <p>
          Users are just strings - there is no signup. Pick any id, like{" "}
          <code>demo</code>.
        </p>
        <CodeBlock code={ADD_ITEM} language="bash" />
        <h3>3. Style an outfit</h3>
        <CodeTabs
          snippets={[
            { label: "curl", code: STYLIZE, language: "bash" },
            { label: "Python", code: STYLIZE_PYTHON, language: "python" },
            { label: "JavaScript", code: STYLIZE_JS, language: "js" },
          ]}
        />
        <p>
          The response has ranked looks, an evaluation with a winner and confidence, the
          weather that was used, and an <code>outfit_id</code> you can send feedback on.
        </p>

        <h2>Errors</h2>
        <p>
          Errors are JSON with a <code>detail</code> field, and the HTTP status matches the
          problem:
        </p>
        <CodeBlock code={ERROR_EXAMPLE} language="json" />
        <table>
          <thead>
            <tr>
              <th>Status</th>
              <th>Meaning</th>
            </tr>
          </thead>
          <tbody>
            <tr><td><code>400</code></td><td>Bad request - e.g. styling with an empty wardrobe</td></tr>
            <tr><td><code>401</code></td><td>Missing, invalid or deleted API key</td></tr>
            <tr><td><code>404</code></td><td>The item, outfit or key does not exist</td></tr>
            <tr><td><code>413</code></td><td>Uploaded image is larger than 10 MB</td></tr>
            <tr><td><code>415</code></td><td>Upload is not an image</td></tr>
            <tr><td><code>422</code></td><td>Validation failed (check the field named in the response)</td></tr>
            <tr><td><code>503</code></td><td>A dependency is down - LLM providers or vision model</td></tr>
          </tbody>
        </table>

        <h2>Rate limits</h2>
        <p>
          The API itself has no rate limits. The LLM providers behind it do have
          free-tier quotas, so STYLA falls back between Gemini, Groq and OpenRouter
          automatically. When every provider is exhausted, the agents still answer using
          their deterministic rules - <code>evaluation.source</code> tells you which path
          produced the result (<code>llm</code> or <code>heuristic</code>).
        </p>
      </div>

      <nav className="docs-cards" aria-label="Next steps">
        <Link href="/docs/api" className="docs-card">
          <span className="label">Reference</span>
          <strong>API reference</strong>
          <span>Every endpoint with parameters, examples and status codes.</span>
        </Link>
        <Link href="/docs/playground" className="docs-card">
          <span className="label">Try it</span>
          <strong>Playground</strong>
          <span>Generate a key and send real requests from the browser.</span>
        </Link>
        <Link href="/docs/mcp" className="docs-card">
          <span className="label">Integrate</span>
          <strong>MCP server</strong>
          <span>Use STYLA as tools inside Hermes, Claude Desktop or any MCP host.</span>
        </Link>
      </nav>
    </article>
  );
}
