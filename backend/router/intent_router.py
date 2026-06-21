"""
Intent router — the brain of the agent. ~30 lines.

Pattern: deterministic Python router → routes to one of:
  - SQL query (no LLM)
  - CP-SAT solver (no LLM)
  - DeepSeek LLM (non-PII)
  - Claude LLM (PII/PHI — requires BAA)

The LLM is a TOOL, not a brain. The router is in control.
"""
import re
from models.schemas import IntentType, RouterDecision
from tools.schedule_tools import query_schedule, request_swap
from tools.llm_tools import call_deepseek, call_claude
from config import settings


# Rule-based intent detection. Add patterns as you see real queries.
INTENT_PATTERNS = {
    IntentType.QUERY_SCHEDULE: [r"when.*next shift", r"my schedule", r"who.*working"],
    IntentType.REQUEST_SWAP: [r"swap", r"trade.*shift", r"switch.*shift"],
    IntentType.FIND_COVERAGE: [r"can'?t work", r"find coverage", r"need someone to cover", r"sick"],
    IntentType.COMPLAINT: [r"union", r"grievance", r"file.*complaint", r"violation"],
}

# PII detection — crude but effective for v1. Expand as you learn.
PII_PATTERNS = [r"\b\d{3}-\d{2}-\d{4}\b", r"\bSSN\b", r"\bpatient\b", r"\bmedical\b"]


def classify(query: str) -> RouterDecision:
    q = query.lower()
    for intent, patterns in INTENT_PATTERNS.items():
        if any(re.search(p, q) for p in patterns):
            contains_pii = any(re.search(p, q) for p in PII_PATTERNS)
            routed_to = "sql" if intent == IntentType.QUERY_SCHEDULE else \
                        "solver" if intent == IntentType.REQUEST_SWAP else \
                        "claude" if contains_pii or intent == IntentType.COMPLAINT else \
                        "deepseek"
            return RouterDecision(
                intent=intent,
                contains_pii=contains_pii,
                routed_to=routed_to,
                confidence=0.85,
            )
    return RouterDecision(intent=IntentType.UNKNOWN, routed_to="deepseek", confidence=0.3)


async def route(query: str) -> dict:
    decision = classify(query)

    if decision.routed_to == "sql":
        return {"decision": decision.model_dump(), "result": await query_schedule(query)}
    elif decision.routed_to == "solver":
        return {"decision": decision.model_dump(), "result": await request_swap(query)}
    elif decision.routed_to == "claude":
        if not settings.anthropic_baa_signed:
            return {"error": "BAA not signed — cannot route PII to Claude. Sign BAA first."}
        return {"decision": decision.model_dump(), "result": await call_claude(query)}
    else:
        return {"decision": decision.model_dump(), "result": await call_deepseek(query)}
