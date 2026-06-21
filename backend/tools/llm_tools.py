"""
LLM tools — DeepSeek for non-PII, Claude for PII/PHI.

CRITICAL: Claude is only called if ANTHROPIC_BAA_SIGNED=true.
Never send employee names, patient data, or PHI to DeepSeek.
"""
from openai import AsyncOpenAI  # DeepSeek uses OpenAI-compatible API
from anthropic import AsyncAnthropic
from config import settings

# DeepSeek client (OpenAI-compatible)
_deepseek = AsyncOpenAI(
    api_key=settings.deepseek_api_key,
    base_url=settings.deepseek_base_url,
) if settings.deepseek_api_key else None

# Anthropic client
_claude = AsyncAnthropic(api_key=settings.anthropic_api_key) if settings.anthropic_api_key else None

# Crude PII redaction before sending to DeepSeek — defense in depth
import re
PII_REDACT_PATTERNS = [
    (re.compile(r"\b[A-Z][a-z]+ [A-Z][a-z]+\b"), "[NAME]"),  # Proper names
    (re.compile(r"\b\d{3}-\d{2}-\d{4}\b"), "[SSN]"),
    (re.compile(r"\b\d{10,}\b"), "[ID]"),
]


def redact_pii(text: str) -> str:
    for pattern, replacement in PII_REDACT_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


async def call_deepseek(query: str, system: str = "You are a workforce scheduling assistant.") -> dict:
    if not _deepseek:
        return {"error": "DEEPSEEK_API_KEY not set"}

    redacted = redact_pii(query)  # Never trust — always redact
    response = await _deepseek.chat.completions.create(
        model=settings.deepseek_model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": redacted},
        ],
        max_tokens=500,
        temperature=0.3,
    )
    return {
        "provider": "deepseek",
        "model": settings.deepseek_model,
        "response": response.choices[0].message.content,
        "tokens_in": response.usage.prompt_tokens,
        "tokens_out": response.usage.completion_tokens,
    }


async def call_claude(query: str, system: str = "You are a workforce scheduling assistant with access to employee data.") -> dict:
    if not settings.anthropic_baa_signed:
        return {"error": "BAA not signed with Anthropic. Cannot send PII/PHI. Sign BAA at https://www.anthropic.com/solutions/healthcare"}
    if not _claude:
        return {"error": "ANTHROPIC_API_KEY not set"}

    response = await _claude.messages.create(
        model=settings.anthropic_model,
        max_tokens=500,
        system=system,
        messages=[{"role": "user", "content": query}],
    )
    return {
        "provider": "anthropic",
        "model": settings.anthropic_model,
        "response": response.content[0].text,
        "tokens_in": response.usage.input_tokens,
        "tokens_out": response.usage.output_tokens,
    }
