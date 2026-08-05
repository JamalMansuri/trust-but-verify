"""Data model for catalog widgets."""

from dataclasses import dataclass, field

REQUIRED_FIELDS = ("sku", "name", "price_cents")


@dataclass
class Widget:
    sku: str
    name: str
    price_cents: int
    tags: list = field(default_factory=list)

    def __post_init__(self):
        if not self.sku:
            raise ValueError("sku is required")
        if self.price_cents < 0:
            raise ValueError("price_cents must be >= 0")

    def to_dict(self) -> dict:
        return {
            "sku": self.sku,
            "name": self.name,
            "price_cents": self.price_cents,
            "tags": list(self.tags),
        }


def from_dict(payload: dict) -> Widget:
    missing = [k for k in REQUIRED_FIELDS if k not in payload]
    if missing:
        raise ValueError(f"missing fields: {', '.join(missing)}")
    return Widget(
        sku=payload["sku"],
        name=payload["name"],
        price_cents=payload["price_cents"],
        tags=list(payload.get("tags", [])),
    )
