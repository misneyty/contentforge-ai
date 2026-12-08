"""Optional LLM hook-polishing via an OpenAI-compatible API.

ContentForge works fully offline with local templates. If (and only if)
these environment variables are set, hooks are additionally polished by
an LLM; any failure silently falls back to the template output.

    CONTENTFORGE_API_KEY   API key (required to enable)
    CONTENTFORGE_API_BASE  default: https://api.openai.com/v1
    CONTENTFORGE_MODEL     default: gpt-4o-mini
"""

from __future__ import annotations

import json
import os
import urllib.request


def is_enabled() -> bool:
    return bool(os.environ.get("CONTENTFORGE_API_KEY"))


def polish_hook(hook: str, platform: str) -> str | None:
    """Return a polished one-line hook, or None if unavailable/failing."""
    if not is_enabled():
        return None
    base = os.environ.get("CONTENTFORGE_API_BASE", "https://api.openai.com/v1")
    model = os.environ.get("CONTENTFORGE_MODEL", "gpt-4o-mini")
    payload = {
        "model": model,
        "messages": [
            {"role": "system",
             "content": "You rewrite social-media hooks. Reply with one line only."},
            {"role": "user",
             "content": f"Make this hook punchier for {platform}, keep the meaning: {hook}"},
        ],
        "temperature": 0.7,
    }
    request = urllib.request.Request(
        f"{base.rstrip('/')}/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {os.environ['CONTENTFORGE_API_KEY']}",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip() or None
    except Exception:
        return None
