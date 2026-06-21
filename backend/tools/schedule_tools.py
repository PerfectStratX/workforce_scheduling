"""Schedule tools — direct SQL + solver calls (no LLM)."""
from solver.scheduler import solve_schedule


async def query_schedule(query: str) -> dict:
    """Day 1: stub. Day 2: parse query → SQL → return schedule."""
    return {"tool": "query_schedule", "message": f"Stub for: {query}", "todo": "Wire to SQLAlchemy"}


async def request_swap(query: str) -> dict:
    """Day 1: stub. Day 2: parse → re-solve with swap constraint."""
    # For now, just demonstrate solver runs
    result = solve_schedule(num_employees=20, num_days=7)
    return {
        "tool": "request_swap",
        "swap_query": query,
        "solve_time_ms": result.solve_time_ms,
        "status": result.status,
        "assignments_count": len(result.assignments),
    }


async def find_coverage(query: str) -> dict:
    """Day 2: LLM extracts constraints → solver finds coverage."""
    return {"tool": "find_coverage", "todo": "Day 2 implementation"}
