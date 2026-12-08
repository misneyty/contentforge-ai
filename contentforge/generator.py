"""Platform draft generation from a single topic brief.

A *brief* is a plain dict (loaded from JSON) with these fields:

    slug           short id used for folder/file naming
    topic          the headline idea
    target_audience  who this is for
    hook           the one-line opening hook
    key_points     list of 3-6 substantive points
    monetization   list of revenue angles this piece supports
    cta            call to action

Each generator returns finished, platform-ready Markdown. Generation is
template-based and deterministic, so the whole pipeline runs offline
with no API keys. If an LLM is configured (see llm.py), hooks get an
extra polished variant line.
"""

from __future__ import annotations

from . import llm

REQUIRED_FIELDS = ("slug", "topic", "target_audience", "hook", "key_points", "monetization", "cta")


def validate_brief(brief: dict) -> None:
    missing = [f for f in REQUIRED_FIELDS if not brief.get(f)]
    if missing:
        raise ValueError(f"Brief is missing required field(s): {', '.join(missing)}")
    if not isinstance(brief["key_points"], list) or len(brief["key_points"]) < 3:
        raise ValueError("Brief needs at least 3 key_points.")


def _hook_block(brief: dict, platform: str) -> str:
    hook = brief["hook"]
    polished = llm.polish_hook(hook, platform)
    if polished and polished != hook:
        return f"{hook}\n\n> AI-polished variant: {polished}"
    return hook


def _numbered(points: list[str]) -> str:
    return "\n".join(f"{i}. {p}" for i, p in enumerate(points, 1))


def _bullets(points: list[str]) -> str:
    return "\n".join(f"- {p}" for p in points)


def xiaohongshu_post(brief: dict) -> str:
    points = _numbered(brief["key_points"])
    tags = " ".join(f"#{t}" for t in brief.get("tags", []))
    return f"""# {brief['topic']}

{_hook_block(brief, 'Xiaohongshu')}

写给{brief['target_audience']}——这一篇把方法讲透，建议先收藏再看。

{points}

**为什么值得你花时间：**
{_bullets(brief['monetization'])}

{brief['cta']}

{tags}
"""


def douyin_script(brief: dict) -> str:
    shots = [
        "| # | Time | Shot | On-screen text / VO |",
        "|---|---|---|---|",
        f"| 1 | 0:00-0:03 | Close-up, direct to camera | HOOK: {brief['hook']} |",
    ]
    t = 3
    for i, point in enumerate(brief["key_points"], 1):
        shots.append(f"| {i + 1} | 0:{t:02d}-0:{t + 9:02d} | Screen recording / B-roll | Point {i}: {point} |")
        t += 9
    shots.append(f"| {len(brief['key_points']) + 2} | 0:{t:02d}-end | Back to camera, recap | {brief['cta']} |")
    return f"""# Douyin Short-Video Script — {brief['topic']}

**Format:** vertical 9:16, target length ~60s
**Audience:** {brief['target_audience']}
**Hook (first 3 seconds decide everything):** {brief['hook']}

## Shot list

{chr(10).join(shots)}

## Production notes

- Captions on for every line; the hook line uses the largest font.
- BGM: low-volume trending track, duck under voice-over.
- Cover frame: the hook as 6-10 big characters + one contrasting keyword.
- Pin a comment repeating the CTA: {brief['cta']}
"""


def bilibili_outline(brief: dict) -> str:
    chapters = []
    t = 0
    chapters.append(f"- 00:00 Intro — {brief['hook']}")
    for i, point in enumerate(brief["key_points"], 1):
        t += 2
        chapters.append(f"- {t:02d}:00 Part {i} — {point}")
    chapters.append(f"- {t + 2:02d}:00 Wrap-up, resources & next episode teaser")
    return f"""# Bilibili Video Outline — {brief['topic']}

**Audience:** {brief['target_audience']}
**Positioning:** the long-form, searchable companion to the short videos on this topic.

## Chapters

{chr(10).join(chapters)}

## Description (paste-ready)

{brief['topic']} — full breakdown for {brief['target_audience']}.

What this video covers:
{_bullets(brief['key_points'])}

{brief['cta']}

## Monetization hooks in this episode

{_bullets(brief['monetization'])}
"""


def x_thread(brief: dict) -> str:
    posts = [f"1/ {brief['hook']}\n\n{brief['topic']} — a thread for {brief['target_audience']} 🧵"]
    for i, point in enumerate(brief["key_points"], 2):
        posts.append(f"{i}/ {point}")
    posts.append(f"{len(brief['key_points']) + 2}/ {brief['cta']}")
    return "# X / Twitter Thread\n\n" + "\n\n---\n\n".join(posts) + "\n"


def english_short_script(brief: dict) -> str:
    lines = [f"HOOK (0-3s): {brief['hook']}"]
    for i, point in enumerate(brief["key_points"], 1):
        lines.append(f"BEAT {i}: {point}")
    lines.append(f"CTA: {brief['cta']}")
    body = "\n".join(lines)
    return f"""# English Short-Video Script — {brief['topic']}

**Format:** vertical 9:16, 45-60s, captions burned in
**Audience:** {brief['target_audience']}

## Script

{body}

## Caption for posting

{brief['topic']} — full breakdown in the pinned comment. {brief['cta']}
"""


GENERATORS = {
    "xiaohongshu.md": xiaohongshu_post,
    "douyin-script.md": douyin_script,
    "bilibili-outline.md": bilibili_outline,
    "x-thread.md": x_thread,
    "english-short.md": english_short_script,
}


def generate_package(brief: dict) -> dict[str, str]:
    """Return {filename: markdown} for every platform."""
    validate_brief(brief)
    return {name: fn(brief) for name, fn in GENERATORS.items()}
