"""FastAPI entry — Day 1 skeleton."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from db.client import init_db, close_db
from router.intent_router import router as intent_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_db()


app = FastAPI(
    title="Workforce Scheduler API",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health():
    return {"status": "ok", "version": "0.1.0", "env": settings.environment}


@app.post("/agent")
async def agent_endpoint(query: str):
    """Single entry point for all user queries. Router decides what happens."""
    return await intent_router.route(query)


# Direct solver endpoint for testing (bypasses router)
@app.post("/solve")
async def solve_endpoint(employees: int = 50, days: int = 7):
    from solver.scheduler import solve_schedule
    return solve_schedule(num_employees=employees, num_days=days)
