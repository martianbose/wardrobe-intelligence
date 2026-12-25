import pytest
from fastapi.testclient import TestClient
from pydantic import TypeAdapter, ValidationError

from scripts.generate_catalog import build_catalog
from src.api.main import app
from src.ranking.scorer import audience_matches
from src.schemas import Audience, CatalogItem

ADAPTER = TypeAdapter(CatalogItem)


def test_unisex_crossover() -> None:
    assert audience_matches(Audience.UNISEX, Audience.MENS) is True
    assert audience_matches(Audience.UNISEX, Audience.WOMENS) is True
    assert audience_matches(Audience.MENS, Audience.WOMENS) is False


def test_recommend_endpoint_top_k_and_breakdown() -> None:
    client = TestClient(app)
    res = client.get(
        "/recommend",
        params={"audience": "mens", "max_formality_gap": 2, "top_k": 3},
    )
    assert res.status_code == 200
    body = res.json()
    assert len(body["outfit"]) == 3
    assert len(body["recommendations"]) <= 3
    top = body["recommendations"][0]
    assert set(top["breakdown"].keys()) == {"formality_spread", "color_bonus"}
    assert top["breakdown"]["formality_spread"] <= 2


def test_recommend_no_match_formality_gap() -> None:
    client = TestClient(app)
    res = client.get("/recommend", params={"audience": "unisex", "max_formality_gap": 0})
    assert res.status_code == 200
    body = res.json()
    assert body["count"] == 0
    assert body["score"] == 0.0
    assert body["outfit"] == []
    assert body["recommendations"] == []


def test_generated_catalog_count_and_coverage() -> None:
    rows = build_catalog(count=200, seed=42)
    assert len(rows) == 200
    assert all(not row["title"].startswith(" ") for row in rows)

    parsed = [ADAPTER.validate_python(row) for row in rows]
    audiences = {item.audience for item in parsed}
    categories = {item.category for item in parsed}

    assert audiences == {Audience.MENS, Audience.WOMENS, Audience.UNISEX}
    assert categories == {"clothing", "footwear", "accessories"}
    assert len({item.sku_id for item in parsed}) == 200


@pytest.mark.parametrize(
    "bad_payload",
    [
        {
            "sku_id": "BAD-001",
            "title": "Over-formal Coat",
            "brand": "Northloom",
            "audience": "mens",
            "color_family": "navy",
            "formality": 6,
            "category": "clothing",
            "slot": "outerwear",
            "fabric_blend": "100% wool",
        },
        {
            "sku_id": "BAD-002",
            "title": "Mystery Item",
            "brand": "Kestrel",
            "audience": "unisex",
            "color_family": "slate",
            "formality": 2,
            "category": "fragrance",
        },
        {
            "sku_id": "BAD-003",
            "title": "Incomplete Boot",
            "brand": "Kestrel",
            "audience": "womens",
            "color_family": "espresso",
            "formality": 3,
            "category": "footwear",
        },
        {
            "sku_id": "BAD-004",
            "title": "Incomplete Belt",
            "brand": "Fieldwork",
            "audience": "unisex",
            "color_family": "charcoal",
            "formality": 3,
            "category": "accessories",
            "slot": "belt",
        },
    ],
)
def test_schema_validation_errors(bad_payload: dict) -> None:
    with pytest.raises(ValidationError):
        ADAPTER.validate_python(bad_payload)
