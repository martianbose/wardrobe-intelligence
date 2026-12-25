from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Any

from pydantic import TypeAdapter

from src.schemas import CatalogItem

ADAPTER = TypeAdapter(CatalogItem)

AUDIENCES = ("mens", "womens", "unisex")
BRANDS = (
    "Northloom",
    "AtelierNord",
    "Kestrel",
    "Fieldwork",
    "AlderThread",
    "SolsticeSupply",
    "HarborCraft",
    "VerveForm",
)
COLORS = (
    "charcoal",
    "oat",
    "navy",
    "olive",
    "espresso",
    "slate",
    "ivory",
    "terracotta",
)
SUSTAINABILITY_TAGS = (
    "RWS wool",
    "GOTS organic cotton",
    "FSC viscose lining",
    "recycled lug sole",
    "traceable linen",
    "chrome-free tan",
    "post-consumer nylon",
)

CLOTHING_SPECS: list[tuple[str, str, str, tuple[int, int], tuple[int, int]]] = [
    ("Merino Crewneck Sweater", "top", "100% merino wool", (240, 340), (2, 4)),
    ("Structured Linen Trench", "outerwear", "70% linen 30% organic cotton", (210, 290), (3, 5)),
    ("Tailored Pleated Trouser", "bottom", "65% wool 35% recycled polyester", (260, 360), (3, 5)),
    ("Heavyweight Boxy Tee", "top", "100% organic cotton", (220, 310), (1, 3)),
    ("Draped Midi Shift Dress", "one_piece", "80% TENCEL lyocell 20% linen", (170, 240), (3, 5)),
    ("Waxed Field Jacket", "outerwear", "100% waxed cotton", (300, 420), (2, 4)),
    ("Relaxed Chino Pant", "bottom", "98% organic cotton 2% elastane", (250, 330), (2, 4)),
    ("Utility Boiler Suit", "one_piece", "97% cotton 3% elastane", (280, 360), (2, 3)),
]

FOOTWEAR_SPECS: list[tuple[str, str, bool, tuple[int, int]]] = [
    ("Weatherproof Derby Boot", "lug rubber", True, (3, 5)),
    ("Minimalist Court Trainer", "cupsole rubber", False, (1, 3)),
    ("Suede Penny Loafer", "leather welt", False, (3, 5)),
    ("Trail Runner Sneaker", "Vibram compound", True, (1, 2)),
    ("Chelsea Rain Boot", "vulcanized rubber", True, (2, 4)),
    (" Woven Strap Sandal", "cork footbed", False, (1, 3)),
]

ACCESSORY_SPECS: list[tuple[str, str, str, str | None, tuple[int, int]]] = [
    ("Canvas Weekender Tote", "bag", "organic canvas", "brushed steel", (2, 4)),
    ("Full-Grain Dress Belt", "belt", "vegetable-tanned leather", "antique brass", (3, 5)),
    ("Field Chronograph Watch", "watch", "recycled steel", "matte gunmetal", (2, 4)),
    ("Acetate Keyhole Frames", "eyewear", "bio-acetate", "silver pin", (2, 4)),
    ("Brushed Wool Scarf", "scarf", "RWS merino", None, (2, 4)),
    ("Structured Dad Cap", "hat", "washed twill", "brass clasp", (1, 2)),
]

CUT_FITS = ("slim", "regular", "relaxed", "oversized")
SIZE_SYSTEMS = ("EU", "US", "UK", "CM")
WIDTHS = ("narrow", "standard", "wide")


def build_catalog(count: int = 200, seed: int = 42) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    category_cycle = ["clothing", "clothing", "footwear", "accessories"]
    records: list[dict[str, Any]] = []

    for idx in range(1, count + 1):
        category = category_cycle[(idx - 1) % len(category_cycle)]
        audience = rng.choice(AUDIENCES)
        brand = rng.choice(BRANDS)
        color = rng.choice(COLORS)
        notes = rng.sample(SUSTAINABILITY_TAGS, k=rng.randint(1, 2))

        if category == "clothing":
            title, slot, fabric, (gsm_lo, gsm_hi), (f_lo, f_hi) = rng.choice(CLOTHING_SPECS)
            if audience == "mens" and slot == "one_piece":
                title, slot, fabric, (gsm_lo, gsm_hi), (f_lo, f_hi) = CLOTHING_SPECS[5]
            row: dict[str, Any] = {
                "sku_id": f"APP-{idx:03d}",
                "title": f"{title} #{idx}",
                "brand": brand,
                "audience": audience,
                "color_family": color,
                "formality": rng.randint(f_lo, f_hi),
                "sustainability_notes": notes,
                "category": "clothing",
                "slot": slot,
                "fabric_blend": fabric,
                "gsm": rng.randint(gsm_lo, gsm_hi),
                "cut_fit": rng.choice(CUT_FITS),
            }
        elif category == "footwear":
            title, sole, weather_proof, (f_lo, f_hi) = rng.choice(FOOTWEAR_SPECS)
            row = {
                "sku_id": f"FTW-{idx:03d}",
                "title": f"{title} #{idx}",
                "brand": brand,
                "audience": audience,
                "color_family": color,
                "formality": rng.randint(f_lo, f_hi),
                "sustainability_notes": notes,
                "category": "footwear",
                "size_system": rng.choice(SIZE_SYSTEMS),
                "width": rng.choice(WIDTHS),
                "sole_type": sole,
                "weather_proof": weather_proof,
            }
        else:
            title, slot, material, hardware, (f_lo, f_hi) = rng.choice(ACCESSORY_SPECS)
            row = {
                "sku_id": f"ACC-{idx:03d}",
                "title": f"{title} #{idx}",
                "brand": brand,
                "audience": audience,
                "color_family": color,
                "formality": rng.randint(f_lo, f_hi),
                "sustainability_notes": notes,
                "category": "accessories",
                "slot": slot,
                "material": material,
                "hardware_finish": hardware,
            }

        ADAPTER.validate_python(row)
        records.append(row)

    return records


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic SKU catalog JSONL.")
    parser.add_argument("--count", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("data/samples/catalog.jsonl"))
    args = parser.parse_args()

    records = build_catalog(count=args.count, seed=args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", encoding="utf-8") as fh:
        for row in records:
            fh.write(json.dumps(row) + "\n")

    print(f"Wrote {len(records)} validated SKUs to {args.out}")


if __name__ == "__main__":
    main()
