<div align="center">

<img src="assets/styla-logo.png" alt="STYLA logo" width="140" />

# STYLA

### Multi-Agent AI Fashion Intelligence System

*A multi-agent stylist for students, professionals and developers: daily outfits, event looks, wardrobe intelligence and color advice - weather aware, memory backed, and evaluated.*

<br/>

[![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-15-black?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![TypeScript](https://img.shields.io/badge/TypeScript-Strict-blue?style=for-the-badge&logo=typescript)](https://www.typescriptlang.org/)
[![Supabase](https://img.shields.io/badge/Supabase-PostgreSQL-green?style=for-the-badge&logo=supabase)](https://supabase.com/)
[![Gemini](https://img.shields.io/badge/Google-Gemini-orange?style=for-the-badge&logo=google)](https://ai.google.dev/)
[![Groq](https://img.shields.io/badge/Groq-Fast_Inference-black?style=for-the-badge)](https://groq.com/)
[![MCP](https://img.shields.io/badge/MCP-Model_Context_Protocol-purple?style=for-the-badge)](https://modelcontextprotocol.io/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)
[![Status](https://img.shields.io/badge/Project-Complete_%26_Verified-success?style=for-the-badge)](https://github.com/Khushi1310-nayak/STYLA)

</div>

---

## Overview

Choosing what to wear every day is a small decision that costs real time and mental energy - and generic AI answers ("wear a nice shirt") ignore the things that actually matter: your wardrobe, the weather, the occasion and your colors.

STYLA is a multi-agent fashion intelligence system that turns a request like *"date night, 18°C, I have a black blazer and white sneakers"* into two complete, ranked outfits with plain-word reasoning and a confidence score. Specialized agents each own one dimension of styling, an orchestrator fans the request out to all of them, and an evaluation agent merges and ranks the result - the same architecture whether it runs as a REST API, an MCP server inside another agent, or the editorial web studio.

It also remembers: wardrobes, style profiles, outfit history and 👍/👎 feedback persist across sessions, and feedback is fed back into later evaluations.

---

## Core Features

| Feature | What it does |
| --- | --- |
| **Multi-agent styling council** | Trend, weather, color & body shape, event formality, wardrobe, outfit and accessories agents, coordinated by one orchestrator |
| **LLM evaluation judge** | Ranks every candidate, explains the winner and reports a confidence score - with a deterministic fallback when every free tier is exhausted |
| **Weather intelligence** | Live current conditions from Open-Meteo (free, no key) or a manual temperature for offline demos |
| **Wardrobe memory** | Wardrobe items, style profiles, outfit history and feedback persisted in SQLite (zero config) or Supabase (PostgreSQL) |
| **Photo-to-wardrobe vision** | Upload a clothing photo and get a validated tag draft (category, color, seasons, formality, confidence) to confirm |
| **Provider failover** | Gemini → Groq → OpenRouter with automatic fallback and a circuit breaker for dead providers |
| **Editorial web studio** | Next.js app: occasion chips, temperature, live-weather city, wardrobe management, animated loader and ranked outfit cards |
| **MCP server** | Eight STYLA tools over stdio, usable from Hermes Agent, Claude Desktop or any MCP host |
| **Feedback loop** | 👍/👎 per saved outfit, summarized into the context of later evaluations so looks improve over time |
| **Evaluation harness** | Golden-set metrics (completeness, formality gap, season match, diversity, confidence) with an optional LLM judge |
| **API auth** | Every endpoint except `/health` requires an `X-API-Key`; the app refuses to start without a configured key |
| **Agent skill package** | A self-contained `SKILL.md` published on Agensi for any compatible agent |

---

## System Architecture

```mermaid
graph TD
    subgraph Clients ["Clients"]
        WebUI["Next.js Web Studio (web/)"]
        MCPHost["MCP Hosts (Hermes Agent, Claude Desktop, ...)"]
        HTTPClient["HTTP Clients"]
    end

    subgraph Backend ["FastAPI Backend (styla/api)"]
        Auth["X-API-Key Auth"]
        Orchestrator["STYLA Orchestrator"]
        subgraph Council ["Agent Council"]
            Trend["Trend Agent"]
            Weather["Weather Agent"]
            Color["Color & Body Agent"]
            Event["Event Agent"]
            Wardrobe["Wardrobe Agent"]
            Outfit["Outfit Agent"]
            Accessories["Accessories Agent"]
            Vision["Wardrobe Vision Agent"]
            Evaluator["Evaluation Agent"]
        end
        LLM["LLM Client (fallback + circuit breaker)"]
    end

    subgraph Data ["Memory & Storage"]
        SQLite["SQLite (default)"]
        Supabase["Supabase PostgreSQL (optional)"]
        Uploads["Local Uploads (/media)"]
    end

    subgraph External ["External Services"]
        Gemini["Google Gemini"]
        Groq["Groq"]
        OpenRouter["OpenRouter"]
        Meteo["Open-Meteo"]
    end

    WebUI --> Auth
    HTTPClient --> Auth
    MCPHost --> MCP["MCP Server (styla.mcp_server)"]
    MCP --> Orchestrator
    Auth --> Orchestrator
    Orchestrator --> Council
    Council --> LLM
    Council --> Meteo
    LLM --> Gemini
    LLM --> Groq
    LLM --> OpenRouter
    Orchestrator --> SQLite
    Orchestrator --> Supabase
    Vision --> Uploads
```

---

## Tech Stack

| Category | Technology |
| --- | --- |
| **Language** | Python 3.11+, TypeScript (Strict Mode) |
| **Backend** | FastAPI, Uvicorn |
| **Frontend** | Next.js 15 (App Router), React 19, Framer Motion |
| **Styling** | Hand-written CSS design system (cream & ink editorial theme) |
| **Database** | SQLite (default), Supabase PostgreSQL via PostgREST |
| **LLM Providers** | Google Gemini, Groq, OpenRouter (multi-provider fallback) |
| **Vision** | Gemini multimodal input for wardrobe photo tagging |
| **Tools & Data** | Open-Meteo (weather, no key), Model Context Protocol (FastMCP) |
| **Testing** | pytest, FastAPI TestClient, live Supabase integration test |
| **Version Control** | Git & GitHub |

---

## REST API

All endpoints require `X-API-Key` except `/health`. Interactive docs at `http://127.0.0.1:8000/docs`.

| Endpoint | Method | Description |
| :--- | :---: | :--- |
| `/health` | `GET` | Status, storage backend and configured LLM providers (public) |
| `/users/{user_id}/wardrobe` | `GET` | List the user's wardrobe items |
| `/users/{user_id}/wardrobe` | `POST` | Add an item (category, color, seasons, formality) |
| `/users/{user_id}/wardrobe/{item_id}` | `DELETE` | Remove an item |
| `/users/{user_id}/wardrobe/scan` | `POST` | Upload a clothing photo, get a vision-tagged draft |
| `/users/{user_id}/profile` | `PUT` | Update preferred colors, dislikes and body shape |
| `/stylize` | `POST` | Run the agent team, save the outfit, return ranked looks |
| `/users/{user_id}/history` | `GET` | Past outfits, newest first |
| `/feedback` | `POST` | 👍/👎 on a saved outfit |
| `/keys` | `POST` / `GET` | Create / list API keys (master key only) |
| `/keys/{key_id}` | `DELETE` | Revoke an API key (master key only) |

Generated keys authenticate every endpoint except key management, which is
master-only. Keys are stored as SHA-256 hashes - the plaintext is shown exactly
once, at creation.

### Developer docs & playground

The web app ships its own docs at `http://localhost:3000/docs`, split into
sub-pages with a sidebar: **Overview** (quickstart, auth, errors), **API
reference** (every endpoint with parameters, response examples and status
codes), **Playground** (self-serve key generation/revocation plus a live request
runner), and **MCP server** (tools, host configuration and an example session).
Playground requests go through a whitelisted server-side proxy to the real API.

---

## MCP Server

`python -m styla.mcp_server` exposes STYLA over stdio to any MCP host:

| Tool | What it does |
| --- | --- |
| `style_outfit` | Full agent-team run, saved to history |
| `list_wardrobe` / `add_wardrobe_item` / `remove_wardrobe_item` | Wardrobe management |
| `scan_wardrobe_photo` | Vision-tag a clothing photo |
| `update_profile` | Store colors, dislikes, body shape |
| `outfit_history` / `rate_outfit` | Review and rate past looks |

---

## Testing & Evaluation

The default suite is fully offline; integration tests hit real services only when asked.

```bash
python -m pytest -q                    # 48 offline tests
python -m pytest -m integration -q     # live Supabase roundtrip (self-cleaning)
```

| Area | Coverage |
| --- | --- |
| Orchestrator | Full flow, seeded reproducibility, history recording |
| LLM client | JSON extraction, provider fallback, circuit breaker |
| Storage | SQLite CRUD, preferences, outfits, feedback, reconnect persistence |
| API | Auth (401 without/wrong key), wardrobe CRUD, stylize, history, feedback |
| Vision | Tag validation, clamping, rejection, upload + media serving, cleanup |
| MCP tools | All eight tools against a throwaway database |
| Evaluation harness | Metric scoring, golden-set run, preference context building |
| Supabase | Live integration test for users, wardrobe, outfits and feedback |

### Evaluation harness

```bash
python scripts/run_eval.py                 # offline, deterministic
python scripts/run_eval.py --llm           # real LLM agents
python scripts/run_eval.py --llm --judge   # + LLM-as-judge scores
python scripts/run_eval.py --out eval_report.md
```

Metrics across a three-case golden set: **completeness, accessorization, formality gap, season match, diversity, confidence and pass rate**.

---

## Screenshots

| View | Preview |
| --- | --- |
| Landing page | ![Landing page](assets/screenshots/01-landing.png) |
| Styling loader | ![Styling loader](assets/screenshots/02-styling-loader.png) |
| Wardrobe management | ![Wardrobe management](assets/screenshots/03-wardrobe.png) |
| Outfit recommendations | ![Outfit recommendations](assets/screenshots/04-outfit-result.png) |

---

## Getting Started

### 1. Clone

```bash
git clone https://github.com/Khushi1310-nayak/STYLA.git
cd STYLA
```

### 2. Install

```bash
pip install -e .
```

### 3. Environment

Create `.env` in the project root. See `.env.example` for the full list.

```env
# LLM PROVIDERS (ONLY ONE IS REQUIRED)
GEMINI_API_KEY=
GROQ_API_KEY=
OPENROUTER_API_KEY=

# STORAGE (SUPABASE IS OPTIONAL - SQLITE IS THE DEFAULT)
SUPABASE_URL=
SUPABASE_KEY=
STORAGE_BACKEND=auto   # auto | sqlite | supabase

# API AUTHENTICATION
STYLA_API_KEY=
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# MODEL OVERRIDES (OPTIONAL)
GEMINI_MODEL=gemini-flash-latest
GROQ_MODEL=openai/gpt-oss-120b
OPENROUTER_MODEL=nvidia/nemotron-3.5-lightning:free
LLM_PROVIDER_ORDER=gemini,groq,openrouter
GEMINI_THINKING_BUDGET=0
```

**Key generation**

| Secret | Command |
| --- | --- |
| `STYLA_API_KEY` | `python -c "import secrets; print(secrets.token_urlsafe(32))"` |
| Supabase tables | Run `supabase/schema.sql` in the Supabase SQL editor (re-run after updates - it now includes the `api_keys` table) |

### 4. Run the API

```bash
python run_api.py
```

Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### 5. Run the web studio (optional)

```bash
cd web
npm install
copy .env.example .env.local    # then set STYLA_API_KEY
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

### Utility scripts

```bash
python demo.py                    # the two demo flows from the capstone notebook
python scripts/check_providers.py  # one tiny call per configured LLM provider
python scripts/check_mcp.py        # list the MCP server's tools over stdio
python scripts/check_vision.py photo.jpg --provider gemini
```

---

## Roadmap

- [x] Multi-agent styling core with deterministic fallbacks
- [x] Multi-provider LLM client (Gemini / Groq / OpenRouter) with circuit breaker
- [x] FastAPI backend with SQLite and Supabase storage
- [x] Wardrobe photo vision tagging (API + MCP)
- [x] Editorial Next.js web studio
- [x] MCP server with the full tool surface
- [x] Feedback loop and evaluation harness
- [x] Agent skill published on Agensi
- [x] Camera upload flow in the web studio (mobile capture + desktop picker, scan → confirm)
- [x] Wardrobe photo gallery and outfit feedback (👍/👎) in the studio
- [x] Outfit history view and style-profile moodboard in the studio
- [x] PWA service worker (offline shell, production only)
- [x] Supabase Storage for wardrobe images (with local-disk fallback)
- [ ] Public deployment (Vercel + Render/Cloud Run)
- [ ] Virtual try-on / outfit image generation
- [x] Per-user authorization on the API (keys bound to a user, Supabase JWT verification)
- [x] Per-user authentication UI in the studio (Supabase email/password login; demo mode when signed out)

---

## Contributing

Contributions are welcome. Fork the repository, create a feature branch, and submit a pull request.

---

## License

MIT License.

---

## Author

**Manisa Nayak** - Student · Full-Stack Developer · AI Product Builder

| Platform | Link |
| --- | --- |
| GitHub | [@Khushi1310-nayak](https://github.com/Khushi1310-nayak) |
| LinkedIn | [Manisa Nayak](https://www.linkedin.com/in/manisa-nayak-185bb5378/) |
| Agensi | [STYLA skill](https://www.agensi.io/skills/styla-ai-fashion-stylist-wardrobe-concierge) |

---

<div align="center">

If you found STYLA interesting or useful, please consider giving it a **Star** on GitHub.

</div>
