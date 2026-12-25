from enum import Enum
from typing import Annotated, Literal, Union
from pydantic import BaseModel, Field


class Audience(str, Enum):
    MENS = "mens"
    WOMENS = "womens"
    UNISEX = "unisex"


class BaseSKU(BaseModel):
    sku_id: str
    title: str
    brand: str
    audience: Audience
    color_family: str
    formality: int = Field(ge=1, le=5)
    sustainability_notes: list[str] = Field(default_factory=list)


class ApparelSKU(BaseSKU):
    category: Literal["clothing"]
    slot: Literal["top", "bottom", "outerwear", "one_piece"]
    fabric_blend: str
    gsm: int | None = None
    cut_fit: Literal["slim", "regular", "relaxed", "oversized"] = "regular"


class FootwearSKU(BaseSKU):
    category: Literal["footwear"]
    size_system: Literal["EU", "US", "UK", "CM"] = "EU"
    width: Literal["narrow", "standard", "wide"] = "standard"
    sole_type: str
    weather_proof: bool = False


class AccessorySKU(BaseSKU):
    category: Literal["accessories"]
    slot: Literal["bag", "belt", "watch", "eyewear", "scarf", "hat"]
    material: str
    hardware_finish: str | None = None


CatalogItem = Annotated[
    Union[ApparelSKU, FootwearSKU, AccessorySKU],
    Field(discriminator="category"),
]
