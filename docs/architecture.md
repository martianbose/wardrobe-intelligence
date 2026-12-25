# Wardrobe Intelligence Architecture

```mermaid
flowchart LR
    GEN[scripts/generate_catalog.py] -->|TypeAdapter validation| JSONL[(data/samples/catalog.jsonl)]
    JSONL --> API[src/api/main.py FastAPI]
    SCHEMAS[src/schemas.py Pydantic v2 SKUs] --> API
    SCHEMAS --> GEN
    API -->|audience_matches + gap filter| RANK[src/ranking/scorer.py]
    RANK -->|ranked 3-piece outfit| API
    CI[.github/workflows/ci.yml] -->|compileall, catalog check, pytest| TESTS[tests/test_catalog.py]
    TESTS --> API
```
