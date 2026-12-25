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


def test_recommend_endpoint() -> None:
    client = TestClient(app)
    res = client.get("/recommend", params={"audience": "mens", "max_formality_gap": 2})
    assert res.status_code == 200
    body = res.json()
    assert len(body["outfit"]) == 3


def test_generated_catalog_count_and_coverage() -> None:
    rows = build_catalog(count=200, seed=42)
    assert len(rows) == 200

    parsed = [ADAPTER.validate_python(row) for row in rows]
    audiences = {item.audience for item in parsed}
    categories = {item.category for item in parsed}

    assert audiences == {Audience.MENS, Audience.WOMENS, Audience.UNISEX}
    assert categories == {"clothing", "footwear", "accessories"}
    assert len({item.sku_id for item in parsed}) == 200


@pytest.mark.parametrize(
    "bad_payload",
    [
        # Formality out of 1..5 range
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
        # Unknown category
        {
            "sku_id": "BAD-002",
            "title": "Mystery Item",
            "brand": "Kestrel",
            "audience": "unisex",
            "color_family": "slate",
            "formality": 2,
            "category": "fragrance",
        },
        # Missing required footwear field (sole_type)
        {
            "sku_id": "BAD-003",
            "title": "Incomplete Boot",
            "brand": "Kestrel",
            "audience": "womens",
            "color_family": "espresso",
            "formality": 3,
            "category": "footwear",
        },
        # Missing required accessory field (material)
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
