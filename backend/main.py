import logging

from fastapi import FastAPI, HTTPException, Query, Request, Response as HTTPResponse
from fastapi.middleware.cors import CORSMiddleware
from database.db_config import SessionLocal, Product, init_db

from urllib.parse import urlparse, parse_qs

from parsers import SHOP_PARSERS
from parsers.catalog import shop_catalog
from parsers.music_and_audio.pars_audiohifi import fetch_photo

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


@app.get("/search/photos/audiohifi/{product_id}")
def audiohifi_photo(product_id: int):
    with SessionLocal() as db:
        row = db.query(Product.product_url, Product.img_url).filter_by(
            id=product_id, shop_name="audiohifi"
        ).first()
    if not row:
        raise HTTPException(status_code=404)
    photo = fetch_photo(row.product_url, row.img_url)
    if not photo:
        raise HTTPException(status_code=502)
    content, mime = photo
    return HTTPResponse(content, media_type=mime, headers={
        "Cache-Control": "public, max-age=3600", "X-Content-Type-Options": "nosniff",
    })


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

    results = []
    failed = []

    for shop in dict.fromkeys(shops.split('-')):
        parser = SHOP_PARSERS.get(shop)
        if parser is None:
            continue
        try:
            results.append(parser(query, fuzzy_search, inaccuracy))
        except Exception:
            failed.append(shop)
            logging.exception("Search failed in %s", shop)

    result = []

    for shop in results:
        for res in shop:
            item = Item()
            item.title = res.title
            item.price = res.price
            item.img = res.img_url
            if res.shop_name == "audiohifi" and res.img_url:
                item.img_fallback = f"/search/photos/audiohifi/{res.id}"
            item.url = res.product_url
            item.shop = res.shop_name
            result.append(item)

    response = Response("done", result)
    if failed:
        response.failed_shops = failed
    return response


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
