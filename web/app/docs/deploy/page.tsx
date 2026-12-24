import type { Metadata } from "next";

import { CodeBlock } from "@/components/docs/CodeBlock";

export const metadata: Metadata = {
  title: "Deploy & self-host - STYLA",
  description: "Run STYLA locally or deploy it: Supabase, Render for the API, Vercel for the web UI.",
};

const LOCAL_API = `pip install -e .
copy .env.example .env       # then fill in your keys
python run_api.py           # http://127.0.0.1:8000`;

const LOCAL_WEB = `cd web
npm install
copy .env.example .env.local # STYLA_API_URL + STYLA_API_KEY
npm run dev                # http://localhost:3000`;

const ENV_BACKEND = `# .env (backend)
GEMINI_API_KEY=
GROQ_API_KEY=
OPENROUTER_API_KEY=

SUPABASE_URL=
SUPABASE_KEY=
SUPABASE_JWT_SECRET=       # optional: enables Supabase user-token auth
STORAGE_BACKEND=auto        # auto | sqlite | supabase
RATE_LIMIT_PER_MINUTE=120

STYLA_API_KEY=             # master key for the API
CORS_ORIGINS=https://your-app.vercel.app
UPLOADS_DIR=uploads

GEMINI_MODEL=gemini-flash-latest
GROQ_MODEL=openai/gpt-oss-120b
OPENROUTER_MODEL=nvidia/nemotron-3.5-lightning:free
LLM_PROVIDER_ORDER=gemini,groq,openrouter
GEMINI_THINKING_BUDGET=0`;

const ENV_WEB = `# web/.env.local
STYLA_API_URL=https://your-api.onrender.com
STYLA_API_KEY=             # same master key as the API`;

const RENDER_START = `uvicorn styla.api.app:build_default_app --factory --host 0.0.0.0 --port $PORT`;

export default function DeployPage() {
  return (
    <article className="docpage">
      <header className="docpage__head">
        <p className="label">Ship it</p>
        <h1 className="display docpage__title">
          Deploy &amp; self-host<span>.</span>
        </h1>
        <p className="docpage__lead">
          Run it on your laptop, or put the API on Render and the UI on Vercel - all on free
          tiers, with Supabase holding the data.
        </p>
      </header>

      <div className="prose">
        <h2 id="local">1. Run it locally</h2>
        <CodeBlock code={LOCAL_API} language="bash" />
        <CodeBlock code={LOCAL_WEB} language="bash" />

        <h2 id="environment">2. Environment variables</h2>
        <p>
          Only one LLM provider key is required. Supabase is optional (SQLite is the
          default). <code>STYLA_API_KEY</code> is required by the API.
        </p>
        <CodeBlock code={ENV_BACKEND} language="env" />
        <CodeBlock code={ENV_WEB} language="env" />
        <p>
          Generate the master key with{" "}
          <code>{`python -c "import secrets; print(secrets.token_urlsafe(32))"`}</code>.
          Keep the same value in the API and the web app.
        </p>

        <h2 id="supabase">3. Database (Supabase)</h2>
        <p>
          Create a project, then run <code>supabase/schema.sql</code> in the SQL editor. It
          creates <code>users</code>, <code>wardrobe_items</code>, <code>outfits</code>,{" "}
          <code>feedback</code> and <code>api_keys</code>. Copy the Project URL and the
          service role key into <code>.env</code>. Re-run the file after updates - it is
          idempotent.
        </p>

        <h2 id="render">4. API on Render (or Fly.io)</h2>
        <ol>
          <li>render.com → New → Web Service → connect the repository.</li>
          <li>Runtime Python, Build Command <code>pip install -e .</code>.</li>
          <li>
            Start Command:
            <CodeBlock code={RENDER_START} language="bash" />
          </li>
          <li>Add the backend environment variables above.</li>
        </ol>
        <p>
          Prefer always-on over free-and-sleepy? The repo also ships a{" "}
          <code>Dockerfile</code> and <code>fly.toml</code> for Fly.io: install flyctl, run{" "}
          <code>fly auth login</code>, <code>fly apps create</code> with a unique name,{" "}
          <code>fly secrets set</code> with the same variables, then{" "}
          <code>fly deploy</code>. Fly&apos;s smallest machine is about $2/month (card
          required); Render&apos;s free tier sleeps after ~15 idle minutes.
        </p>

        <h2 id="vercel">5. Web UI on Vercel</h2>
        <ol>
          <li>vercel.com → Add New → Project → import the repository.</li>
          <li>
            Set <strong>Root Directory</strong> to <code>web</code> (Next.js is detected).
          </li>
          <li>
            Add <code>STYLA_API_URL</code> (the Render URL) and <code>STYLA_API_KEY</code>.
          </li>
          <li>Deploy.</li>
        </ol>

        <h2 id="verify">6. Close the loop</h2>
        <p>
          Set the API&apos;s <code>CORS_ORIGINS</code> to the exact Vercel URL, redeploy the
          API, then open <code>https://your-app.vercel.app/docs</code> → Playground →
          generate a key → run <code>GET /health</code>. A <code>200</code> with{" "}
          <code>storage: SupabaseStorage</code> means everything is wired.
        </p>

        <h2 id="gotchas">Gotchas</h2>
        <ul>
          <li>
            Render&apos;s free tier sleeps after ~15 minutes idle - the first request warms
            it up in ~50 seconds.
          </li>
          <li>
            Wardrobe photos are written to local disk (<code>UPLOADS_DIR</code>), which is
            ephemeral on Render. Move uploads to Supabase Storage before relying on them in
            production.
          </li>
          <li>
            Never commit <code>.env</code> or <code>web/.env.local</code> - they are
            gitignored. The master key belongs on the server only.
          </li>
          <li>Rotate every key that has ever been shared in a chat or screenshot.</li>
        </ul>
      </div>
    </article>
  );
}
