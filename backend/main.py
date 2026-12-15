import logging
from concurrent.futures import ThreadPoolExecutor
from functools import partial

from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from database.db_config import SessionLocal, Product, init_db

from urllib.parse import urlparse, parse_qs

from parsers import SHOP_PARSERS
from parsers.catalog import shop_catalog

init_db()

app = FastAPI(title="buybye API")

origins = [
    "http://localhost.tiangolo.com",
    "https://localhost.tiangolo.com",
    "http://localhost",
    "http://localhost:8080",
    "http://localhost:8001",
    "http://127.0.0.1:8001",
    "http://127.0.0.1:3006"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins = origins,
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"]
)

class Response:
    def __init__(self, status, items):
        self.status = status
        self.items = items

class Item:
    title: str
    price: str
    img: str
    url: str
    shop: str


@app.get("/")
async def home():
    return {"status": "working", "message": "Welcome! buybye backend API is running"}

@app.get("/search/shops")
def list_shops():
    return shop_catalog()


@app.get("/{full_path:path}")
def find_stuff(query: str = "", shops: str = "", fuzzy_search: bool = True, inaccuracy: int = Query(10, ge=0, le=100)):
    # print(parameters)
    # print(request.url.query)
    # print(request.url)
    # parsed = urlparse(request.url)
    # params = parse_qs(parsed.query)
    # search = params["query"]
    query = query.strip()
    if not query:
        return Response("done", [])

    fetch = partial(search_shop, query=query, fuzzy_search=fuzzy_search, inaccuracy=inaccuracy)
    items = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for products in pool.map(fetch, selected):
            for product in products:
                item = Item()
                item.title = product.title
                item.price = product.price
                item.img = product.img_url
                item.url = product.product_url
                item.shop = product.shop_name
                items.append(item)

    for shop in dict.fromkeys(shops.split('-')):
        parser = SHOP_PARSERS.get(shop)
        if parser is None:
            continue
        try:
            results.append(parser(query, fuzzy_search, inaccuracy))
        except Exception:
            logging.exception("Search failed in %s", shop)        

    result = []

    for shop in results:
        for res in shop:
            item = Item()
            item.title = res.title
            item.price = res.price
            item.img = res.img_url
            item.url = res.product_url
            item.shop = res.shop_name
            result.append(item)

    return Response("done", result)


# @app.get("/search/{search}")
# async def search_products(query: str = Query(None, min_length=2)):
#     db = SessionLocal()
#     try:
#         if not query:
#             return []
#         results = db.query(Product).filter(
#             Product.title.ilike(f"%{query}%")
#         ).order_by(Product.price.asc()).all()
        
#         return results
#     except Exception as e:
#         return {"error": f"Database search failed: {e}"}
#     finally:
#         db.close()


""" TODO
 first, should implement fuzzy search
  second, need to group all the results. like, the same items from different shops are united into a single group with lowest price shown,
  and different items are separated. reduces clutter and improves readability
   third, search usually gives hundreds of results. that's normal, shops sites work similarly
"""
