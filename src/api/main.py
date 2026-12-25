import json
from pathlib import Path
from typing import Annotated
from fastapi import FastAPI, Query
from pydantic import TypeAdapter
from src.ranking.scorer import audience_matches, score_breakdown
from src.schemas import Audience, CatalogItem

app = FastAPI(title="Wardrobe Intelligence API")
CATALOG_PATH = Path(__file__).resolve().parents[2] / "data/samples/catalog.jsonl"
ADAPTER = TypeAdapter(CatalogItem)


def load_catalog() -> list[CatalogItem]:
    if not CATALOG_PATH.exists():
        return []
    rows = []
    for line in CATALOG_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(ADAPTER.validate_json(line))
    return rows


def prune_candidates(items: list[CatalogItem], limit: int) -> list[CatalogItem]:
    ordered = sorted(items, key=lambda x: (x.formality, x.sku_id))
    if len(ordered) <= limit:
        return ordered
    step = len(ordered) / limit
    return [ordered[int(i * step)] for i in range(limit)]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/recommend")
def recommend(
    audience: Annotated[Audience, Query()] = Audience.UNISEX,
    max_formality_gap: Annotated[int, Query(ge=0, le=4)] = 1,
    top_k: Annotated[int, Query(ge=1, le=20)] = 3,
    max_candidates_per_slot: Annotated[int, Query(ge=1, le=50)] = 12,
) -> dict:
    catalog = [item for item in load_catalog() if audience_matches(item.audience, audience)]
    clothing = prune_candidates([i for i in catalog if i.category == "clothing"], max_candidates_per_slot)
    footwear = prune_candidates([i for i in catalog if i.category == "footwear"], max_candidates_per_slot)
    accessories = prune_candidates([i for i in catalog if i.category == "accessories"], max_candidates_per_slot)

    ranked: list[tuple[float, dict]] = []
    for c in clothing:
        for f in footwear:
            for a in accessories:
                combo = [c, f, a]
                breakdown = score_breakdown(combo)
                if int(breakdown["formality_spread"]) > max_formality_gap:
                    continue
                entry = {
                    "score": breakdown["score"],
                    "breakdown": {
                        "formality_spread": breakdown["formality_spread"],
                        "color_bonus": breakdown["color_bonus"],
                    },
                    "outfit": [json.loads(i.model_dump_json()) for i in combo],
                }
                ranked.append((float(breakdown["score"]), entry))

    ranked.sort(key=lambda pair: pair[0], reverse=True)
    top_outfits = [entry for _, entry in ranked[:top_k]]

    return {
        "audience": audience.value,
        "top_k": top_k,
        "count": len(top_outfits),
        "score": top_outfits[0]["score"] if top_outfits else 0.0,
        "outfit": top_outfits[0]["outfit"] if top_outfits else [],
        "recommendations": top_outfits,
    }
