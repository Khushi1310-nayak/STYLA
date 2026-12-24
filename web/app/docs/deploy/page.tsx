import type { Metadata } from "next";

import { CodeBlock } from "@/components/docs/CodeBlock";

export const metadata: Metadata = {
  title: "Deploy & self-host - STYLA",
  description: "Run STYLA locally or deploy it: Render (free plan) for the API, Vercel for the web UI, Supabase for data.",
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
          Run it on your laptop, or deploy the API on Render (free plan, no card) and the
          web UI on Vercel - with Supabase holding the data. The Vercel domain can also
          proxy the API paths, so one link serves everything.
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

        <h2 id="render">4. API on Render (free, no card)</h2>
        <p>
          <strong>Blueprint:</strong> render.com → New → Blueprint → connect this repo.
          The committed <code>render.yaml</code> pins <code>plan: free</code> - without
          that field the blueprint defaults to a paid instance and asks for a card, which
          is the usual trap.
        </p>
        <p>
          <strong>Manual:</strong> New → Web Service → connect the repo, region Singapore,
          branch <code>main</code>, Runtime Python, then:
        </p>
        <CodeBlock code={RENDER_START} language="bash" />
        <p>
          with Build Command <code>pip install -e .</code> and Instance Type{" "}
          <strong>Free</strong>. Either way, add the backend environment variables from
          section 2 (including <code>LLM_PROVIDER_ORDER</code> with cloudflare last).
          Your API ends up at <code>https://styla-api-xxxx.onrender.com</code> - check{" "}
          <code>/health</code> in a browser.
        </p>

        <h2 id="vercel">5. Web UI on Vercel</h2>
        <ol>
          <li>vercel.com → Add New → Project → import the repository.</li>
          <li>
            Set <strong>Root Directory</strong> to <code>web</code> (Next.js is detected).
          </li>
          <li>
            Add <code>STYLA_API_URL</code> (the Render URL, no trailing slash) and{" "}
            <code>STYLA_API_KEY</code> (the same master key as the API).
          </li>
          <li>Deploy.</li>
        </ol>
        <p>
          Then set the API&apos;s <code>CORS_ORIGINS</code> to the exact Vercel domain and
          redeploy the API from the Render dashboard (Manual Deploy). Because the web
          app rewrites <code>/health</code>, <code>/stylize</code>,{" "}
          <code>/users/*</code>, <code>/keys/*</code> and <code>/feedback</code> to the
          backend, the Vercel domain alone can serve site, docs, playground and API.
        </p>

        <h2 id="verify">6. Verify</h2>
        <p>
          Open your app URL → <code>/docs</code> → Playground → generate a key → run{" "}
          <code>GET /health</code>. A <code>200</code> with{" "}
          <code>storage: SupabaseStorage</code> and all four providers means everything is
          wired. Then seed the studio wardrobe and style one outfit.
        </p>

        <h2 id="gotchas">Gotchas</h2>
        <ul>
          <li>
            Render&apos;s free tier sleeps after ~15 minutes idle - the first request
            warms it up in ~50 seconds. The studio loader covers this.
          </li>
          <li>
            Container disks are ephemeral. Wardrobe photos go to Supabase Storage when
            Supabase is configured; the local <code>UPLOADS_DIR</code> fallback is only
            for offline development.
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
