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
| 3 | Wardrobe intelligence (vision tagging of clothing photos) | next |
| 4 | Next.js UI (editorial, mobile-first PWA) | |
| 5 | Feedback loop + evaluation harness | |

## Repository structure

```
styla/
├── demo.py                     # same demo runs as the original notebook
├── run_api.py                  # starts the FastAPI server on 127.0.0.1:8000
├── pyproject.toml
├── .env.example                # copy to .env and add your provider keys
├── supabase/
│   └── schema.sql              # Postgres tables for the Supabase backend
├── scripts/
│   ├── check_providers.py      # one tiny call per configured LLM provider
│   └── smoke_api.py            # end-to-end check against a running API
├── styla/
│   ├── config.py               # tiny .env loader (no python-dotenv needed)
│   ├── models.py               # WardrobeItem, UserProfile
│   ├── utils.py                # color harmony, formality distance, season mapping
│   ├── memory.py               # SessionMemory (per-request)
│   ├── demo_data.py            # seed wardrobe used by demo + tests
│   ├── evaluation.py           # recommendation pass/fail checks
│   ├── prompt_library.py       # loads prompts from styla/prompts/*.md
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
│   ├── prompts/                # agent prompts (trend, color_body, accessories, evaluator)
│   └── tools/
│       ├── llm.py              # multi-provider LLM client with automatic fallback
│       └── weather.py          # Open-Meteo current weather (free, no key)
└── tests/
    ├── test_smoke.py
    ├── test_llm.py
    ├── test_storage.py
    └── test_api.py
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
| `HF_TOKEN` | Hugging Face | Open models via Inference Providers (set `HF_MODEL`) |
| `MISTRAL_API_KEY` | Mistral | Fallback |

Optional model overrides: `GEMINI_MODEL`, `GROQ_MODEL`, `OPENROUTER_MODEL`,
`MISTRAL_MODEL`, and `LLM_PROVIDER_ORDER` (default
`gemini,groq,openrouter,mistral`).

`GEMINI_THINKING_BUDGET=0` disables Gemini's "thinking" tokens, which otherwise
can consume the whole response budget on short JSON outputs.

Provider notes (verified December 2026):

- **Gemini** - works with the `gemini-flash-latest` alias (free tier; capacity
  spikes return 503, which the fallback chain absorbs).
- **Groq** - works with `openai/gpt-oss-120b`.
- **OpenRouter** - works with `nvidia/nemotron-3.5-lightning:free`; free model
  availability and rate limits rotate, so check
  `https://openrouter.ai/models?max_price=0` if one stops working.
- **Hugging Face** - the token can list models through the OpenAI-compatible
  router at `router.huggingface.co`, but inference returns `402` without PRO or
  pre-paid credits (as of December 2026), so it is not in the default provider
  order. The provider stays supported in code for when credits exist.
- **Mistral** - the API key is valid but the account currently has no free
  budget (`402`), so it stays last in the chain.

The client tries providers in that order and moves to the next one whenever a
call fails (quota, network, retired model), so a dead free tier never breaks the
app - each agent also has a deterministic fallback.

## Run it

```bash
python demo.py          # two demo flows (LLM when keys exist, offline otherwise)
python -m pytest -q     # tests (never call the network)

python run_api.py       # REST API on http://127.0.0.1:8000/docs
python scripts/smoke_api.py  # end-to-end check while the API runs
```

Both demo runs use a fixed RNG seed, so the heuristic parts are reproducible.

## REST API

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status, storage backend, LLM providers |
| GET | `/users/{user_id}/wardrobe` | List wardrobe items |
| POST | `/users/{user_id}/wardrobe` | Add an item (201) |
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

## Author

Manisa Nayak - capstone project for the Google 5-Day AI Agents Intensive.
