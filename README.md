# STYLA - Multi-Agent AI Fashion Stylist

A multi-agent fashion intelligence system that recommends daily outfits, event
looks, trends and personalized styling using real-time data.

This repository started as a Kaggle capstone notebook and is being turned into a
real product, one phase at a time.

| Phase | Goal | Status |
|---|---|---|
| 0 | Refactor the notebook into a clean Python package | done |
| 1 | Real agent brain: multi-provider LLM client, prompts, Open-Meteo weather | done |
| 2 | FastAPI backend + persistent storage (SQLite default, Supabase option) | done |
| 3 | Wardrobe intelligence (vision tagging of clothing photos) | done - live check pending Gemini quota |
| 4 | Next.js UI (editorial, mobile-first) | done |
| 5 | Feedback loop + evaluation harness | done |

## Repository structure

```
styla/
├── demo.py                     # same demo runs as the original notebook
├── run_api.py                  # starts the FastAPI server on 127.0.0.1:8000
├── pyproject.toml
├── .env.example                # copy to .env and add your provider keys
├── supabase/
│   └── schema.sql              # Postgres tables for the Supabase backend
├── skills/
│   └── styla-fashion-stylist/
│       └── SKILL.md            # agent skill package for skill marketplaces
├── web/                        # Next.js UI (App Router, TypeScript)
│   ├── app/                    # landing page, /studio, API proxy routes
│   ├── components/             # Hero, Studio, OutfitCard, loader, wardrobe panel
│   └── lib/                    # typed API client + shared types
├── scripts/
│   ├── check_providers.py      # one tiny call per configured LLM provider
│   ├── check_vision.py         # tag a photo from the command line
│   ├── check_mcp.py            # list the MCP server's tools over stdio
│   ├── demo_mcp_client.py      # drive the MCP server like a host agent
│   ├── run_eval.py             # evaluation suite CLI (offline / --llm / --judge)
│   └── smoke_api.py            # end-to-end check against a running API
├── styla/
│   ├── config.py               # tiny .env loader (no python-dotenv needed)
│   ├── models.py               # WardrobeItem, UserProfile
│   ├── utils.py                # color harmony, formality distance, season mapping
│   ├── memory.py               # SessionMemory (per-request)
│   ├── demo_data.py            # seed wardrobe used by demo + tests
│   ├── evaluation.py           # recommendation pass/fail checks
│   ├── eval_harness.py         # golden-set metrics + optional LLM judge
│   ├── preferences.py          # feedback/history -> agent prompt context
│   ├── prompt_library.py       # loads prompts from styla/prompts/*.md
│   ├── uploads.py              # local image storage for wardrobe photos
│   ├── mcp_tools.py            # tool implementations for the MCP server
│   ├── mcp_server.py           # MCP server (stdio) for Hermes / Claude / ...
│   ├── orchestrator.py         # StylaOrchestrator - coordinates the agent team
│   ├── api/
│   │   ├── app.py              # FastAPI app factory + routes
│   │   └── schemas.py          # Pydantic request/response models
│   ├── storage/
│   │   ├── base.py             # Storage protocol
│   │   ├── sqlite.py           # zero-config default backend
│   │   └── supabase.py         # PostgREST backend (requires schema.sql)
│   ├── agents/
│   │   ├── base.py             # AgentBase (name, memory, logging)
│   │   ├── wardrobe.py         # inventory management
│   │   ├── trend.py            # trend discovery (LLM + fallback)
│   │   ├── weather.py          # weather adaptation (Open-Meteo + fallback)
│   │   ├── color_body.py       # color palette + body shape (LLM + fallback)
│   │   ├── event.py            # occasion formality constraints
│   │   ├── outfit.py           # combination search + heuristic ranking
│   │   ├── accessories.py      # finishing touches (LLM + fallback)
│   │   └── evaluator.py        # LLM-as-judge ranking + rationale
│   ├── ranking/
│   │   └── heuristics.py       # deterministic scorer kept as fallback ranker
│   ├── prompts/                # agent prompts (trend, color_body, accessories, evaluator, wardrobe_scan)
│   └── tools/
│       ├── llm.py              # multi-provider LLM client with automatic fallback
│       └── weather.py          # Open-Meteo current weather (free, no key)
└── tests/
    ├── test_smoke.py
    ├── test_llm.py
    ├── test_storage.py
    ├── test_api.py
    ├── test_wardrobe_vision.py
    ├── test_mcp_tools.py
    ├── test_eval_harness.py
    └── test_supabase_integration.py
```

## Setup

```bash
copy .env.example .env    # Windows
# then fill in at least one provider key
```

Keys used by the project:

| Variable | Provider | Notes |
|---|---|---|
| `GEMINI_API_KEY` | Google Gemini | Primary provider (free tier) |
| `GROQ_API_KEY` | Groq | Fast fallback |
| `OPENROUTER_API_KEY` | OpenRouter | Fallback, free model variants |

The API also requires `STYLA_API_KEY` - any long random string, e.g.
`python -c "import secrets; print(secrets.token_urlsafe(32))"`. Clients send it
as the `X-API-Key` header. `CORS_ORIGINS` (comma-separated) controls which
browser origins may call the API.

Optional model overrides: `GEMINI_MODEL`, `GROQ_MODEL`, `OPENROUTER_MODEL`,
and `LLM_PROVIDER_ORDER` (default `gemini,groq,openrouter`).

`GEMINI_THINKING_BUDGET=0` disables Gemini's "thinking" tokens, which otherwise
can consume the whole response budget on short JSON outputs.

Provider notes (verified December 2026):

- **Gemini** - works with the `gemini-flash-latest` alias (free tier; capacity
  spikes return 503/429, which the fallback chain absorbs).
- **Groq** - works with `openai/gpt-oss-120b` and is the most reliable provider.
- **OpenRouter** - works with `nvidia/nemotron-3.5-lightning:free`; free model
  availability and rate limits rotate, so check
  `https://openrouter.ai/models?max_price=0` if one stops working.

The client tries providers in that order and moves to the next one whenever a
call fails (quota, network, retired model), so a dead free tier never breaks the
app - each agent also has a deterministic fallback.

## Run it

```bash
python demo.py          # two demo flows (LLM when keys exist, offline otherwise)
python -m pytest -q     # offline tests (never call the network)

python -m pytest -m integration -q   # live Supabase test (uses .env, cleans up after itself)

python run_api.py       # REST API on http://127.0.0.1:8000/docs
python scripts/smoke_api.py  # end-to-end check while the API runs
```

Both demo runs use a fixed RNG seed, so the heuristic parts are reproducible.

## REST API

Every endpoint except `/health` requires the `X-API-Key` header (the
`STYLA_API_KEY` from `.env`). The app refuses to start without a configured key.

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status, storage backend, LLM providers |
| GET | `/users/{user_id}/wardrobe` | List wardrobe items |
| POST | `/users/{user_id}/wardrobe` | Add an item (201) |
| POST | `/users/{user_id}/wardrobe/scan` | Upload a photo, get auto-tag draft + stored image |
| DELETE | `/users/{user_id}/wardrobe/{item_id}` | Remove an item (204 / 404) |
| PUT | `/users/{user_id}/profile` | Update style preferences |
| POST | `/stylize` | Run the agent team, save the outfit, return `outfit_id` |
| GET | `/users/{user_id}/history` | Past outfits, newest first |
| POST | `/feedback` | 👍/👎 on a saved outfit |

Interactive docs: `http://127.0.0.1:8000/docs`.

### Storage

- **SQLite (default)** - a local `styla.db` file, zero setup. Set
  `STYLA_DB_PATH` to change it.
- **Supabase** - set `SUPABASE_URL` and `SUPABASE_KEY` (service role key) and
  run `supabase/schema.sql` in the Supabase SQL editor once. The API then uses
  PostgREST automatically.

## Feedback loop & evaluation

- **Feedback loop** - `POST /feedback` stores 👍/👎 per saved outfit. On every
  `/stylize` (and MCP `style_outfit`), `styla/preferences.py` summarizes liked
  and disliked looks, comments and recent outfits into a preference context
  that the evaluation agent receives - so later looks are steered by earlier
  votes.
- **Evaluation harness** - `styla/eval_harness.py` runs a golden set of three
  requests (different wardrobes and occasions) through the orchestrator and
  scores each result on completeness, accessorization, formality gap, season
  match, diversity and confidence.

```bash
python scripts/run_eval.py                 # offline, deterministic
python scripts/run_eval.py --llm           # real LLM agents
python scripts/run_eval.py --llm --judge   # + LLM-as-judge scores
python scripts/run_eval.py --out eval_report.md
```

The command prints the aggregate summary and optionally writes markdown +
JSON reports.

### Wardrobe photo scanning

`POST /users/{user_id}/wardrobe/scan` accepts a multipart image upload, stores
it under `UPLOADS_DIR` (default `uploads/`, served at `/media/<filename>`) and
returns a validated draft:

```json
{"label": "White Linen Shirt", "category": "top", "color": "white",
 "season_tags": ["summer"], "formality": 2, "confidence": 0.91,
 "image_path": "3f2a....png"}
```

Confirm or edit it with `POST /users/{user_id}/wardrobe` (pass `image_path`).
Vision needs an image-capable model - Gemini Flash works out of the box; Groq's
current model is text-only. CLI check: `python scripts/check_vision.py photo.jpg`.

## Web UI

```bash
cd web
copy .env.example .env.local   # then fill STYLA_API_KEY (server-side only)
npm install
npm run dev                   # http://localhost:3000
```

The FastAPI backend must be running (`python run_api.py`). The UI is an
editorial cream-and-ink design with custom CSS, animated outfit cards and
loaders. Browser calls go to Next.js route handlers (`/api/stylize`,
`/api/wardrobe`), which proxy to the backend - the API key never reaches the
browser.

## MCP server (optional)

`styla/mcp_server.py` exposes STYLA as MCP tools over stdio - `style_outfit`,
`add_wardrobe_item`, `list_wardrobe`, `remove_wardrobe_item`,
`scan_wardrobe_photo`, `update_profile`, `outfit_history` and `rate_outfit` - so
any MCP host (Hermes Agent, Claude Desktop, ...) can act as a conversational
front-end while STYLA stays the brain.

```bash
pip install -e .[mcp]
python -m styla.mcp_server        # run the server (stdio)
python scripts/check_mcp.py       # list its tools from a client
```

Register it in the host as a stdio server with command `python` and args
`["-m", "styla.mcp_server"]`, working directory = this repository.

## Author

Manisa Nayak - capstone project for the Google 5-Day AI Agents Intensive.
