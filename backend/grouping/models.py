from dataclasses import dataclass, field
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class OfferInput:
    id: int
    title: str
    price: Decimal | float | str
    currency: str = "BYN"
    shop: str = ""
    url: str = ""
    facts: dict | None = None


@dataclass(slots=True)
class ProductProfile:
    title: str
    kind: str
    fields: dict[str, str]
    tokens: frozenset[str]
    identifiers: frozenset[tuple[str, str]]
    conflicts: frozenset[str]
    sources: dict[str, str] = field(default_factory=dict)

    @property
    def model_key(self):
        return self.kind, self.fields.get('brand'), self.fields.get('model')

    @property
    def configuration(self):
        return self.model_key, tuple(sorted((k, v) for k, v in self.fields.items() if k not in ('color', 'price_kind', 'appliance_series')))

    @property
    def variant(self):
        return self.configuration, self.fields.get('color')


@dataclass(frozen=True, slots=True)
class Decision:
    is_same: bool
    reason: str
    similarity: float | None = None
    matches: tuple[str, ...] = ()
    conflicts: tuple[str, ...] = ()
    missing: tuple[str, ...] = ()
    version: int = 1


@dataclass(frozen=True, slots=True)
class Group:
    best_offer_id: int
    other_offer_ids: list[int]

    @property
    def offers_count(self):
        return 1 + len(self.other_offer_ids)
