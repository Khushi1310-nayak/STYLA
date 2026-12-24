import type { Metadata } from "next";

import { CodeBlock } from "@/components/docs/CodeBlock";

export const metadata: Metadata = {
  title: "Deploy & self-host - STYLA",
  description: "Run STYLA locally or deploy it: one combined container on Cloud Run or Hugging Face Spaces, backed by Supabase.",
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
          Run it on your laptop, or deploy one combined container - web UI and API behind
          a single URL - on Google Cloud Run or Hugging Face Spaces, both free within
          limits, with Supabase holding the data.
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

        <h2 id="container">4. One container, one link (Cloud Run or Spaces)</h2>
        <p>
          The repo&apos;s <code>Dockerfile</code> builds one image containing both
          processes: the Next.js server listens on <code>$PORT</code> and proxies{" "}
          <code>/api/*</code> server-side, while <code>/health</code>,{" "}
          <code>/stylize</code>, <code>/users/*</code>, <code>/keys/*</code> and{" "}
          <code>/feedback</code> are rewritten to the internal FastAPI server. One URL
          serves the site, the docs, the playground and the API itself.
        </p>
        <p>
          <strong>Google Cloud Run (free within limits).</strong> Link a billing account
          (usage inside the free tier - 2M requests/month - is $0), pick region{" "}
          <code>asia-south1</code> (Mumbai), deploy from the repo Dockerfile, and set the
          backend environment variables plus <code>STYLA_API_KEY</code>. Memory 1GiB
          minimum is comfortable; CPU can stay at the default.
        </p>
        <p>
          <strong>Hugging Face Spaces (free CPU).</strong> Create a Docker Space, push
          this repo into it (or point a Space at it), and set the same variables as Space
          secrets. The free CPU Basic tier (2 vCPU) runs both processes; the Space sleeps
          when idle and wakes on the first request.
        </p>
        <p>
          <strong>Oracle Cloud Always Free VM (truly $0).</strong> Create an Always Free
          Ampere A1 instance (Ubuntu, ARM64) in your home region, open ports 22 and 80 in
          the VCN security list, then on the VM: install Docker, clone this repo, copy{" "}
          <code>.env.vm.example</code> to <code>.env.vm</code> with your keys, and run{" "}
          <code>docker compose up -d --build</code>. The app serves on{" "}
          <code>http://&lt;public-ip&gt;/</code> - add a domain and Caddy later if you want
          HTTPS.
        </p>
        <p>
          Either way, set <code>STYLA_API_KEY</code> (the master key), the provider keys
          and the Supabase variables from section 2. <code>STYLA_API_URL</code> is
          internal in this setup and defaults to{" "}
          <code>http://127.0.0.1:8000</code> - the Dockerfile already sets it.
        </p>

        <h2 id="split">5. Alternative: split deploy</h2>
        <p>
          Prefer the classic two-service setup? Deploy the API anywhere Python runs
          (Render, Fly.io - the start command is{" "}
          <code>uvicorn styla.api.app:build_default_app --factory</code>) and the web app
          on Vercel with Root Directory <code>web</code>, then set the API&apos;s{" "}
          <code>CORS_ORIGINS</code> to the exact Vercel domain and redeploy the API.
        </p>
        <CodeBlock code={RENDER_START} language="bash" />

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
            Free tiers sleep (Render, Spaces) - the first request after idle can take
            ~50 seconds while the container wakes.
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
