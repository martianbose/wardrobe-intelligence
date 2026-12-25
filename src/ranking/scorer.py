from src.schemas import Audience, CatalogItem


def audience_matches(item_audience: Audience, target: Audience) -> bool:
    if target == Audience.UNISEX:
        return item_audience == Audience.UNISEX
    return item_audience in (target, Audience.UNISEX)


def compatibility_score(items: list[CatalogItem]) -> float:
    if not items:
        return 0.0
    spread = max(i.formality for i in items) - min(i.formality for i in items)
    colors = {i.color_family for i in items}
    color_bonus = 0.2 if len(colors) <= 2 else 0.0
    return round(max(0.0, 1.0 - 0.2 * spread + color_bonus), 3)
