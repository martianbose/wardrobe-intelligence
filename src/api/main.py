import json
from pathlib import Path
from typing import Annotated
from fastapi import FastAPI, Query
from pydantic import TypeAdapter
from src.ranking.scorer import audience_matches, compatibility_score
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


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/recommend")
def recommend(
    audience: Annotated[Audience, Query()] = Audience.UNISEX,
    max_formality_gap: Annotated[int, Query(ge=0, le=4)] = 1,
) -> dict:
    catalog = [item for item in load_catalog() if audience_matches(item.audience, audience)]
    clothing = [i for i in catalog if i.category == "clothing"]
    footwear = [i for i in catalog if i.category == "footwear"]
    accessories = [i for i in catalog if i.category == "accessories"]

    best_outfit: list[CatalogItem] = []
    best_score = -1.0
    for c in clothing:
        for f in footwear:
            for a in accessories:
                combo = [c, f, a]
                gap = max(x.formality for x in combo) - min(x.formality for x in combo)
                if gap > max_formality_gap:
                    continue
                score = compatibility_score(combo)
                if score > best_score:
                    best_score = score
                    best_outfit = combo

    return {
        "audience": audience.value,
        "score": best_score if best_outfit else 0.0,
        "outfit": [json.loads(i.model_dump_json()) for i in best_outfit],
    }
