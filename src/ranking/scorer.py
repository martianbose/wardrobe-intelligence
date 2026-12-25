from src.schemas import Audience, CatalogItem


def audience_matches(item_audience: Audience, target: Audience) -> bool:
    if target == Audience.UNISEX:
        return item_audience == Audience.UNISEX
    return item_audience in (target, Audience.UNISEX)


def score_breakdown(items: list[CatalogItem]) -> dict[str, float | int]:
    if not items:
        return {"formality_spread": 0, "color_bonus": 0.0, "score": 0.0}
    spread = max(i.formality for i in items) - min(i.formality for i in items)
    colors = {i.color_family for i in items}
    color_bonus = 0.2 if len(colors) <= 2 else 0.0
    score = round(max(0.0, 1.0 - 0.2 * spread + color_bonus), 3)
    return {
        "formality_spread": spread,
        "color_bonus": color_bonus,
        "score": score,
    }


def compatibility_score(items: list[CatalogItem]) -> float:
    return float(score_breakdown(items)["score"])
