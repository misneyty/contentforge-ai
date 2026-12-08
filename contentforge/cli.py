"""Command-line interface.

    python -m contentforge demo                      # bundled example, no keys needed
    python -m contentforge generate --brief b.json --out out/
    python -m contentforge score    --brief b.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .pipeline import load_brief, run_pipeline
from .scoring import TopicScores, format_score_report, score_topic

_DATA_DIR = Path(__file__).parent / "data"


def _demo_brief() -> dict:
    return load_brief(_DATA_DIR / "example_brief.json")


def cmd_demo(args: argparse.Namespace) -> int:
    brief = _demo_brief()
    out_dir = Path(args.out) if args.out else Path("output") / brief["slug"]
    written = run_pipeline(brief, out_dir)
    print(f"Demo package for: {brief['topic']}")
    print(f"Wrote {len(written)} files to {out_dir}/")
    for path in written:
        print(f"  - {path.name}")
    return 0


def cmd_generate(args: argparse.Namespace) -> int:
    brief = load_brief(args.brief)
    out_dir = Path(args.out) if args.out else Path("output") / brief["slug"]
    written = run_pipeline(brief, out_dir)
    print(f"Package for: {brief['topic']}")
    print(f"Wrote {len(written)} files to {out_dir}/")
    return 0


def cmd_score(args: argparse.Namespace) -> int:
    brief = load_brief(args.brief)
    result = score_topic(TopicScores.from_dict(brief["scores"]))
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(format_score_report(brief["topic"], result), end="")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="contentforge",
        description="Turn one topic brief into a scored, multi-platform content package.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_demo = sub.add_parser("demo", help="Run the bundled example brief end to end.")
    p_demo.add_argument("--out", help="Output directory (default: output/<slug>)")
    p_demo.set_defaults(func=cmd_demo)

    p_gen = sub.add_parser("generate", help="Generate a package from a brief JSON file.")
    p_gen.add_argument("--brief", required=True, help="Path to the brief JSON")
    p_gen.add_argument("--out", help="Output directory (default: output/<slug>)")
    p_gen.set_defaults(func=cmd_generate)

    p_score = sub.add_parser("score", help="Score a brief's topic without generating drafts.")
    p_score.add_argument("--brief", required=True, help="Path to the brief JSON")
    p_score.add_argument("--json", action="store_true", help="Print the score as JSON")
    p_score.set_defaults(func=cmd_score)

    args = parser.parse_args(argv)
    return args.func(args)
