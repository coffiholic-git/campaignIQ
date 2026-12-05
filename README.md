# CampaignIQ

A full-stack marketing intelligence platform: React, FastAPI, PostgreSQL, Python, and the Groq LLM API.

## Features
- Campaign management and daily performance entry
- Customer management with search, status filter and pagination
- Dashboard: revenue, spend, ROI, CTR, conversion rate, cost per conversion, daily trend, channel comparison
- LLM content generation (email, social post, ad copy, blog outline)
- LLM insights for a campaign, based on its stored metrics

## Architecture
    React (Vite) --REST/JSON--> FastAPI --SQLAlchemy--> PostgreSQL
                                   '----HTTPS--> Groq API

The Groq key stays on the server. Metrics are aggregated in SQL; the LLM only explains numbers, it does not calculate the dashboard.

| Path | Contents |
|---|---|
| `backend/app/routers/` | REST endpoints |
| `backend/app/analytics.py` | KPI calculations |
| `backend/app/llm.py` | Groq client and error handling |
| `backend/app/models.py` | campaigns, campaign_metrics, customers |
| `frontend/src/pages/` | React screens |

## Run it
Needs Python 3.10+, Node 20.19+ or 22.12+, and PostgreSQL (or Docker).

**1. Database:** `docker compose up -d`

Upgrading from the version with login? The tables changed, so reset the database first (**this deletes its data**): `docker compose down -v`, then `docker compose up -d`. Without Docker, drop and recreate the `campaigniq` database. Also remove the `JWT_SECRET` line from `.env` (it is ignored).

Without Docker, create a `campaigniq` user (password `campaigniq`) and a database of the same name.

**2. Backend**

    cd backend
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env             # Windows: copy .env.example .env

In `.env`, set `GROQ_API_KEY` (create one at https://console.groq.com/keys). Then:

    python seed.py                   # optional demo data (empty database only)
    uvicorn app.main:app --reload

API docs: http://localhost:8000/docs

**3. Frontend** (second terminal)

    cd frontend
    npm install
    npm run dev

Open http://localhost:5173

## Tests
Create a **separate throwaway database**, because the tests drop all its tables.

    docker compose exec db createdb -U campaigniq campaigniq_test
    cd backend
    TEST_DATABASE_URL=postgresql+psycopg://campaigniq:campaigniq@localhost:5432/campaigniq_test python -m pytest

On Windows PowerShell, set `$env:TEST_DATABASE_URL="..."` first, then run `python -m pytest`.

## Main endpoints
| Method | Path |
|---|---|
| GET | `/api/dashboard` |
| GET, POST | `/api/campaigns`, `/api/customers` |
| GET, PUT, DELETE | `/api/campaigns/{id}` |
| PUT, DELETE | `/api/customers/{id}` |
| PUT | `/api/campaigns/{id}/metrics` |
| DELETE | `/api/campaigns/{id}/metrics/{metric_id}` |
| POST | `/api/ai/content`, `/api/ai/campaigns/{id}/insights` |

## Limitations (not production ready)
- **No authentication:** anyone who can reach the app can view, change and delete all data and use your Groq quota. Run it on your own computer only; do not deploy it publicly or expose it on a network.
- No rate limiting on the AI endpoints.
- Tables are created at startup; there are no migrations (add Alembic before changing the schema).
- Metrics are entered by hand or seeded; no ad-platform integrations.
- Money is shown in INR. Demo data is randomly generated, so its numbers are not real results.
- LLM output can be wrong; review it before use.
- Package versions in `requirements.txt` are not pinned.
- The frontend ships as one large bundle (no code splitting).
