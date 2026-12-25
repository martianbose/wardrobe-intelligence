# wardrobe-intelligence

[![CI](https://github.com/martianbose/wardrobe-intelligence/actions/workflows/ci.yml/badge.svg)](https://github.com/martianbose/wardrobe-intelligence/actions/workflows/ci.yml)

FastAPI service, Pydantic v2 SKU contracts, and deterministic compatibility scoring engine for menswear, womenswear, and unisex apparel, footwear, and accessories.

## Quickstart

```bash
pip install -e ".[dev]"
python3 -m scripts.generate_catalog --count 200
pytest -v
uvicorn src.api.main:app --reload
```

## Repository Architecture

```text
wardrobe-intelligence/
├── .github/workflows/ci.yml
├── data/samples/catalog.jsonl
├── scripts/generate_catalog.py
├── src/schemas.py
├── src/ranking/scorer.py
├── src/api/main.py
└── tests/test_catalog.py
```

## Scoring Formula

- Audience filter: `unisex` matches `unisex`; `mens`/`womens` also allow `unisex` crossover.
- Formality spread: `max(formality) - min(formality)` across `[1, 5]`.
- Color bonus: `+0.2` when at most 2 distinct `color_family` values are present.
- Compatibility score: `round(max(0.0, 1.0 - 0.2 * spread + bonus), 3)`.

## API Query Parameters

| Endpoint | Parameter | Type | Default | Constraints |
| :--- | :--- | :--- | :--- | :--- |
| `GET /health` | - | - | - | - |
| `GET /recommend` | `audience` | `mens \| womens \| unisex` | `unisex` | Enum |
| `GET /recommend` | `max_formality_gap` | `int` | `1` | `0 <= x <= 4` |
