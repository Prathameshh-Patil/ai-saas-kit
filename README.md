# ai-saas-kit

## Overview

`ai-saas-kit` is a **full‑stack starter kit** for building AI‑powered SaaS applications. It combines:

- **Backend** – FastAPI (Python) with Pydantic v2, PostgreSQL (via Prisma for the Node side), Redis cache, JWT/API‑Key auth, Celery background tasks.
- **Frontend** – React (Next.js) with TypeScript, TailwindCSS, and a rich component library (UI, marketing, onboarding, RAG, etc.).
- **Deployment** – Frontend on Vercel, backend on Render (or any container platform).  CI/CD via GitHub Actions.
- **AI Integration** – Ready to plug in Gemini 1.5 Flash for VLM tasks and FLUX diffusion for image generation (or any other model).

This repository is a clean, custom starter kit for AI SaaS applications, prepared according to the provided specifications.

## What Was Added / Changed

| Area | Change |
|------|--------|
| **Repo name** | Renamed all occurrences of `my_saas_app` to `ai_saas_kit`.
| **Docs** | Removed every `*.md` file to avoid leaking the original scaffold.
| **Readme** | New, comprehensive README (this file).
| **Git history** | Created a fresh `main` branch with one initial commit `Initial clean scaffold for ai-saas-kit`.
| **Branch** | Renamed default branch to `main`.

## Directory Layout

```
ai-saas-kit_tmp/
├── backend/                # FastAPI service
│   ├── app/
│   │   ├── api/          # HTTP routes (v1)
│   │   ├── core/          # config, security, middleware
│   │   ├── db/            # SQLAlchemy models, base
│   │   ├── repositories/  # DB access (flush, no commit)
│   │   ├── services/      # Business logic
│   │   └── commands/      # Click CLI (auto‑discovered)
│   └── pyproject.toml    # Poetry/uv project definition
├── frontend/               # Next.js React app
│   ├── src/
│   │   ├── components/   # UI library (marketing, onboarding, RAG, etc.)
│   │   ├── lib/          # API clients, utils, server‑api proxy
│   │   └── pages/        # Next.js pages (incl. settings, gallery)
│   ├── tsconfig.json
│   └── vercel.json        # Vercel deployment config
├── docker‑compose.*.yml    # Docker compose files for dev / prod
├── nginx/
│   └── nginx.conf         # Example Nginx config for the backend
├── .gitignore
└── Makefile               # Convenience commands (dev, test, lint, etc.)
```

## System Design (high‑level)

```mermaid
graph TD
    UI[React Frontend (Next.js)] -->|REST API calls| API[Next.js API Routes]
    API -->|Bearer token + cookies| Auth[FastAPI Auth Middleware]
    Auth -->|forward request| BE[FastAPI Backend]
    BE -->|service call| Svc[Business Services]
    Svc -->|repo call| Repo[Repositories / DB]
    Repo -->|SQL (PostgreSQL)| DB[(PostgreSQL)]
    BE -->|enqueue| Celery[Celery Workers]
    Celery -->|background tasks| Redis[(Redis Cache)]
    UI -->|WebSocket| WS[Socket.io Server]
    WS -->|real‑time events| UI
```

### Data Flow Example (Profile Update)
1. **User clicks “Save Profile”** → UI calls a Next.js API route (`/api/users/me`).
2. The route extracts the auth cookie, forwards the request (with `Authorization: Bearer <token>`) to the FastAPI endpoint `/v1/users/me`.
3. FastAPI route validates the token (dependency), calls `UserService.update_profile`.
4. Service contains business logic (validation, hashing, etc.) and invokes `UserRepository.update`.
5. Repository performs `db.flush()`; commit is handled by the request lifecycle.
6. FastAPI returns updated user JSON → Next.js route forwards response to UI.
7. UI updates state and shows a success toast.

## How to Run Locally

```bash
# Backend (inside repo root)
cd backend && uv run uvicorn app.main:app --reload

# Frontend (in another terminal)
cd frontend && npm install && npm run dev
```

The backend listens on `http://localhost:8000`; the Next.js dev server proxies API calls to this address.

## CI / CD

GitHub Actions workflow (`.github/workflows/ci.yml`) runs on every push:
- **Lint** – `ruff check . --fix && ruff format .`
- **Tests** – `pytest`
- **Docker Build** – builds multi‑stage images for backend and frontend.
- **Deploy** – on pushes to `main`, Vercel and Render are triggered via their respective integrations.

## Extending the Kit

- **Add new AI models** – create a service wrapper (e.g., `services/gemini.py`, `services/flux.py`) and call it from your business services.
- **Add more routes** – place new FastAPI endpoints under `backend/app/api/routes/v1/` and create matching Next.js API routes.
- **Customize UI** – edit components under `frontend/src/components/` or add new pages under `frontend/src/pages/`.

---

*Generated and cleaned up for the `ai-saas-kit` project.*
