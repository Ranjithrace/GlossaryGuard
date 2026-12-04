from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI


def review_translation(
    source_text: str,
    translated_text: str,
    glossary: list[dict[str, str]],
) -> dict[str, Any]:
    """Ask an LLM to review a translation after deterministic glossary checks.

    The model is used as a reviewer, not as the only source of truth. The prompt
    asks for JSON so the UI can present the review consistently.
    """
    client = OpenAI()
    model = os.getenv("OPENAI_MODEL", "gpt-6.2-astra")

    prompt = {
        "task": "Review a translation for meaning preservation, terminology consistency, and fluency.",
        "rules": [
            "Treat glossary target terms as required whenever their source terms appear.",
            "Do not invent errors just to fill the list.",
            "Separate terminology issues from broader meaning/fluency issues.",
            "Return JSON only.",
        ],
        "required_json_shape": {
            "overall": "pass | review | fail",
            "summary": "short explanation",
            "issues": [
                {
                    "type": "terminology | meaning | fluency | omission | other",
                    "severity": "low | medium | high",
                    "explanation": "what is wrong",
                    "suggestion": "how to improve it",
                }
            ],
        },
        "source_text": source_text,
        "translated_text": translated_text,
        "glossary": glossary,
    }

    response = client.responses.create(
        model=model,
        input=json.dumps(prompt, ensure_ascii=False),
    )

    raw = response.output_text.strip()
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].lstrip()

    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        result = {
            "overall": "review",
            "summary": "The model returned a non-JSON response.",
            "issues": [
                {
                    "type": "other",
                    "severity": "low",
                    "explanation": raw,
                    "suggestion": "Review the raw model output manually.",
                }
            ],
        }

    return result
