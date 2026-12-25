# wardrobe-intelligence

[![CI](https://github.com/martianbose/wardrobe-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/martianbose/wardrobe-intelligence/actions/workflows/ci.yml)

FastAPI service, Pydantic v2 discriminated SKU contracts, and deterministic compatibility scoring engine for menswear, womenswear, and unisex apparel, footwear, and accessories.

## Documentation & License

- Architecture diagram: [docs/architecture.md](docs/architecture.md)
- License: [MIT License](LICENSE)

## Quickstart

```bash
pip install -e ".[dev]"
python3 -m scripts.generate_catalog --count 200
pytest -v
uvicorn src.api.main:app --reload
```

## Scoring & Ranking

- Audience filter: unisex matches unisex; mens/womens also allow unisex crossover.
- Candidate pruning: per-slot candidates are deterministically capped via max_candidates_per_slot before scoring.
- Breakdown: formality_spread, color_bonus, and score.

## API Query Parameters

| Endpoint | Parameter | Type | Default | Constraints |
| :--- | :--- | :--- | :--- | :--- |
| GET /health | - | - | - | - |
| GET /recommend | audience | mens or womens or unisex | unisex | Enum |
| GET /recommend | max_formality_gap | int | 1 | 0 to 4 |
| GET /recommend | top_k | int | 3 | 1 to 20 |
| GET /recommend | max_candidates_per_slot | int | 12 | 1 to 50 |
