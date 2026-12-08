"""Self-check for ContentForge AI. Run from the project root:

    python tests/self_check.py

Exits 0 and prints PASS when every check succeeds. Standard library only.
"""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from contentforge.generator import generate_package, validate_brief  # noqa: E402
from contentforge.pipeline import load_brief, run_pipeline  # noqa: E402
from contentforge.scoring import WEIGHTS, TopicScores, score_topic  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    print(f"  [{'ok' if condition else 'FAIL'}] {name}" + (f" — {detail}" if detail and not condition else ""))
    if not condition:
        failures.append(name)


print("ContentForge self-check")

# 1. Scoring model sanity
check("weights sum to 1.0", abs(sum(WEIGHTS.values()) - 1.0) < 1e-9)

known = TopicScores(audience_size=9, monetization=8, production_cost=2, trend_heat=9)
result = score_topic(known)
check("known topic scores 8.5", result["total"] == 8.5, f"got {result['total']}")
check("verdict for 8.5 is Priority", result["verdict"].startswith("Priority"))

cheap = score_topic(TopicScores(audience_size=5, monetization=5, production_cost=0, trend_heat=5))
pricey = score_topic(TopicScores(audience_size=5, monetization=5, production_cost=10, trend_heat=5))
check("cheaper production scores higher", cheap["total"] > pricey["total"])

try:
    TopicScores(audience_size=11, monetization=5, production_cost=5, trend_heat=5).validate()
    check("out-of-range rating rejected", False)
except ValueError:
    check("out-of-range rating rejected", True)

# 2. Brief validation
try:
    validate_brief({"slug": "x"})
    check("incomplete brief rejected", False)
except ValueError:
    check("incomplete brief rejected", True)

# 3. Generation from the bundled demo brief
brief = load_brief(ROOT / "contentforge" / "data" / "example_brief.json")
package = generate_package(brief)
expected = {"xiaohongshu.md", "douyin-script.md", "bilibili-outline.md", "x-thread.md", "english-short.md"}
check("all five platform drafts generated", set(package) == expected)
check("xiaohongshu draft carries the hook", brief["hook"] in package["xiaohongshu.md"])
check("douyin script has a shot list", "Shot list" in package["douyin-script.md"])
check("x thread is numbered", package["x-thread.md"].count("/") >= 3)

# 4. Full pipeline writes real files
with tempfile.TemporaryDirectory() as tmp:
    written = run_pipeline(brief, Path(tmp) / "pkg")
    names = {p.name for p in written}
    check("pipeline writes 8 files", len(written) == 8, f"got {len(written)}")
    check("score.json is valid and matches", json.loads((Path(tmp) / "pkg" / "score.json").read_text(encoding="utf-8"))["total"] == score_topic(TopicScores.from_dict(brief["scores"]))["total"])
    check("index.md written", "index.md" in names)

if failures:
    print(f"\nFAIL — {len(failures)} check(s) failed: {', '.join(failures)}")
    sys.exit(1)
print("\nPASS — all checks succeeded.")
