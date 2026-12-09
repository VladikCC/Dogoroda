from functools import partial

from ..offers import Offer, get_json, parse_offer_feed


DEAL_SEARCH = """
query SearchListingQuery($term: String!, $limit: Int, $params: Any) {
  listing: searchListing(search_term: $term, limit: $limit, offset: 0, params: $params, region: {id: null}) {
    page {
      products {
        product {
          id, discountedPrice, priceCurrency, canShowPrice, nameForCatalog, urlForProductCatalog,
          image(width: 200, height: 200)
        }
      }
    }
  }
}
"""


def deal_offers(base, query):
    payload = get_json("POST", base + "/graphql", json={
        "operationName": "SearchListingQuery",
        "query": DEAL_SEARCH,
        "variables": {
            "term": query, "limit": 58, "params": {"binary_filters": [], "delivery_type": "delivery"},
        },
    })
    for item in payload["data"]["listing"]["page"]["products"]:
        row = item["product"]
        # Deal labels the displayed current ruble amounts with its legacy BYR code.
        if not row.get("canShowPrice") or row.get("priceCurrency") not in {"BYR", "BYN"}:
            continue
        yield Offer(row["nameForCatalog"], row["discountedPrice"], row["urlForProductCatalog"],
                    row.get("image") or "", row["id"])


parse_deal = partial(parse_offer_feed, "deal", "https://deal.by", deal_offers)
