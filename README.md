# Workforce Scheduler — v1 (48-Hour Build)

AI-native workforce scheduling for heavy-workforce industries (security, hospitals, logistics).
Starts with scheduling, scales to full workforce automation.

## Architecture

```
User Query → Intent Router (Python) → ┌─ SQL Query (MCP-style)
                                       ├─ CP-SAT Solver (OR-Tools)
                                       └─ LLM Call (DeepSeek or Claude w/ BAA)
```

The LLM is a **tool**, not a brain. The router is deterministic Python.

## Stack

| Layer | Tech | Notes |
|---|---|---|
| Frontend | Next.js 16 + Tailwind + shadcn/ui | Deploy to Vercel |
| API | FastAPI + Python 3.12 | On Hetzner Nuremberg |
| Solver | OR-Tools CP-SAT | pip install ortools |
| DB | PostgreSQL 16 | Docker on Hetzner |
| LLM (PII) | Claude Haiku 4 + BAA | Anthropic API |
| LLM (generic) | DeepSeek-V3 | DeepSeek API |
| Cache/Locks | Redis 7 | Docker on Hetzner |

## Day 1 Goal (today)

- Server provisioned on Hetzner Nuremberg
- Postgres + Redis running in Docker
- FastAPI skeleton with health endpoint
- CP-SAT solver solves a 50-employee schedule in <500ms
- Next.js frontend deployed to Vercel, hitting FastAPI

## Day 2 Goal (tomorrow)

- Intent router with 4 tools wired
- Claude API integration for swap/coverage requests
- Schedule dashboard UI
- End-to-end demo with a real security company scenario

## Quick Start

```bash
# On Hetzner server (Day 1)
ssh root@your-hetzner-ip
curl -sSL https://raw.githubusercontent.com/your-org/workforce-scheduler/main/scripts/day1_setup.sh | bash

# Local dev
cd backend && pip install -r requirements.txt
uvicorn main:app --reload --port 8000

# Frontend
cd frontend && npm install && npm run dev
```

## Repo Layout

```
workforce-scheduler/
├── backend/
│   ├── main.py                  # FastAPI entry
│   ├── config.py                # Env vars, LLM clients
│   ├── router/
│   │   └── intent_router.py     # 20-line classifier
│   ├── solver/
│   │   └── scheduler.py         # CP-SAT scheduler
│   ├── tools/
│   │   ├── schedule_tools.py    # SQL + solver calls
│   │   └── llm_tools.py         # DeepSeek + Claude wrappers
│   ├── models/
│   │   └── schemas.py           # Pydantic
│   └── db/
│       └── client.py            # SQLAlchemy
├── frontend/
│   └── app/                     # Next.js 16 app router
├── scripts/
│   ├── day1_setup.sh            # Hetzner provisioning
│   └── seed_db.py               # Sample security company
├── docker-compose.yml           # Postgres + Redis
├── .env.example
└── README.md
```
