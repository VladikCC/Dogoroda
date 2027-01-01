"""Translate versioned search results into a bounded grouping request."""
from hashlib import blake2s
import json

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .best_offer import featured_groups, strict_partition
from .engine import group_products
from .models import OfferInput


class OfferReference(BaseModel):
    model_config = ConfigDict(extra='forbid')
    id: int = Field(strict=True, gt=0, le=2147483647)
    revision: str = Field(pattern=r'^[a-f0-9]{32}$')


class GroupRequest(BaseModel):
    model_config = ConfigDict(extra='forbid')
    query: str = Field(default="", max_length=2048)
    strict_variants: bool = Field(default=False, strict=True)
    offers: list[OfferReference] = Field(max_length=10000)

    @model_validator(mode='after')
    def distinct_ids(self):
        if len({x.id for x in self.offers}) != len(self.offers):
            raise ValueError('Offer IDs must be unique')
        return self


def offer_revision(product) -> str:
    fields = [product.id, product.shop_name, product.product_url, product.title,
              product.img_url, str(product.price), getattr(product, 'currency', 'BYN'),
              getattr(product, 'facts', None)]
    data = json.dumps(fields, sort_keys=True, ensure_ascii=False, separators=(',', ':'))
    return blake2s(data.encode(), digest_size=16).hexdigest()


def product_offer(product):
    """Keep initial ranking and subsequent grouping on the same listing facts."""
    return OfferInput(getattr(product, 'id', None), product.title, product.price,
                      getattr(product, 'currency', 'BYN'), product.shop_name,
                      product.product_url or '', getattr(product, 'facts', None))


def group_response(versions, rows, query="", *, strict_variants=False):
    offers = [product_offer(p) for p in rows if offer_revision(p) == versions[p.id]]
    resolved = {offer.id for offer in offers}
    if query:
        groups = featured_groups(query, offers, strict_variants=strict_variants)
    else:
        groups = strict_partition(offers) if strict_variants else group_products(offers)
    return {
        ('featured' if query else 'groups'): [
            {'best_offer_id': g.best_offer_id, 'other_offer_ids': g.other_offer_ids,
             'offers_count': g.offers_count} for g in groups
        ],
        'unresolved_ids': [key for key in versions if key not in resolved],
    }
