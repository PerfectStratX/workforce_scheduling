"""Pydantic schemas — Day 1 minimal."""
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class IntentType(str, Enum):
    QUERY_SCHEDULE = "query_schedule"       # "When is my next shift?" → SQL
    REQUEST_SWAP = "request_swap"           # "Swap my Friday shift" → solver
    FIND_COVERAGE = "find_coverage"         # "I can't work, find coverage" → LLM + solver
    COMPLAINT = "complaint"                 # "Union grievance" → Claude (PII)
    UNKNOWN = "unknown"


class RouterDecision(BaseModel):
    intent: IntentType
    contains_pii: bool = False
    routed_to: str  # "sql" | "solver" | "deepseek" | "claude"
    confidence: float = Field(ge=0.0, le=1.0)


class ShiftAssignment(BaseModel):
    employee_id: int
    day: int  # 0-6
    shift: int  # 0=morning, 1=evening, 2=night


class ScheduleResult(BaseModel):
    assignments: list[ShiftAssignment]
    solve_time_ms: int
    status: str  # "OPTIMAL" | "FEASIBLE" | "INFEASIBLE"
