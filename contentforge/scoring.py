"""Transparent weighted scoring for content topic ideas.

Every candidate topic is rated 0-10 on four dimensions. The model is
deliberately simple and fully documented so a creator can see *why* a
topic ranked the way it did — no black box.

Dimensions and weights
-----------------------
audience_size     0.30  How many people plausibly care about this topic.
monetization      0.35  How directly it can lead to revenue (digital
                        products, affiliate, sponsorship, tutoring...).
                        Weighted highest: reach without revenue is a hobby.
cost_efficiency   0.15  Derived from production_cost (0 = cheap to make,
                        10 = expensive). Cheaper topics score higher.
trend_heat        0.20  How hot the topic is right now.

Final score is on a 0-10 scale.
"""

from __future__ import annotations

from dataclasses import dataclass

WEIGHTS = {
    "audience_size": 0.30,
    "monetization": 0.35,
    "cost_efficiency": 0.15,
    "trend_heat": 0.20,
}


@dataclass
class TopicScores:
    """Raw 0-10 ratings for one topic idea."""

    audience_size: float
    monetization: float
    production_cost: float  # 0 = almost free to produce, 10 = very expensive
    trend_heat: float

    def validate(self) -> None:
        for name in ("audience_size", "monetization", "production_cost", "trend_heat"):
            value = getattr(self, name)
            if not 0.0 <= float(value) <= 10.0:
                raise ValueError(f"{name} must be between 0 and 10, got {value!r}")

    @classmethod
    def from_dict(cls, data: dict) -> "TopicScores":
        scores = cls(
            audience_size=float(data["audience_size"]),
            monetization=float(data["monetization"]),
            production_cost=float(data["production_cost"]),
            trend_heat=float(data["trend_heat"]),
        )
        scores.validate()
        return scores


def verdict_for(total: float) -> str:
    if total >= 8.0:
        return "Priority — produce this week"
    if total >= 6.5:
        return "Strong — schedule it"
    if total >= 5.0:
        return "Viable — batch with similar topics"
    return "Park it — revisit when the angle improves"


def score_topic(scores: TopicScores) -> dict:
    """Return the weighted total, per-dimension breakdown, and a verdict."""
    scores.validate()
    effective = {
        "audience_size": scores.audience_size,
        "monetization": scores.monetization,
        "cost_efficiency": 10.0 - scores.production_cost,
        "trend_heat": scores.trend_heat,
    }
    breakdown = {
        name: {"rating": effective[name], "weight": WEIGHTS[name],
               "contribution": round(effective[name] * WEIGHTS[name], 2)}
        for name in WEIGHTS
    }
    total = round(sum(item["contribution"] for item in breakdown.values()), 2)
    return {"total": total, "breakdown": breakdown, "verdict": verdict_for(total)}


def format_score_report(topic: str, result: dict) -> str:
    lines = [
        f"# Topic Score — {topic}",
        "",
        f"**Total: {result['total']} / 10**",
        f"**Verdict: {result['verdict']}**",
        "",
        "| Dimension | Rating | Weight | Contribution |",
        "|---|---|---|---|",
    ]
    for name, item in result["breakdown"].items():
        lines.append(
            f"| {name} | {item['rating']:g} | {item['weight']:.2f} | {item['contribution']:.2f} |"
        )
    lines += [
        "",
        "Model: audience 0.30 · monetization 0.35 · cost-efficiency 0.15 · trend 0.20.",
        "Cost-efficiency is `10 - production_cost`, so cheaper topics score higher.",
    ]
    return "\n".join(lines) + "\n"
