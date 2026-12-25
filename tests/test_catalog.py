from fastapi.testclient import TestClient
from src.api.main import app
from src.ranking.scorer import audience_matches
from src.schemas import Audience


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
