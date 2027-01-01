from unittest import TestCase
from unittest.mock import Mock, patch

import requests

from parsers import SHOP_PARSERS
from parsers.offers import load_details, Offer
from parsers.catalog import shop_catalog


def response(html, url):
    return Mock(content=('<meta charset="utf-8">' + html).encode(), url=url, headers={})


class StoreAuditRegressions(TestCase):
    def test_details_preserve_success_and_mark_failures(self):
        def load(url):
            if url == "failed":
                raise requests.Timeout()
            if url == "no_price":
                return None
            return Offer("Sony", 10, url)

        for urls, limit, count, partial in [
            (["ok", "no_price"], 2, 1, False),
            (["ok", "failed"], 2, 1, True),
            (["failed"], 1, 0, True),
            (["ok", "next"], 1, 1, True),
            ([], 1, 0, False),
        ]:
            with self.subTest(urls=urls):
                rows = load_details(urls, load, limit=limit)
                self.assertEqual(len(rows), count)
                self.assertEqual(getattr(rows, "incomplete", False), partial)

    @patch("parsers.core.save_products", side_effect=list)
    @patch("parsers.core.requests.request")
    def test_medoptica(self, request, save):
        card = '''<div class="product-thumb">
            <div class="image"><img data-src="/image/cache/tonometr.jpg"></div>
            <div class="caption"><div class="product-name">
                <a href="/index.php?route=product/product&amp;path=86_59&amp;product_id=1778">Автоматический тонометр JUMPER HWA20</a>
            </div><p class="price"><span class="price_no_format_1778">65.00 р.</span></p>
            <div class="cart"><button class="btn-general">В корзину</button></div></div></div>'''
        unavailable = card.replace("1778", "1779").replace("<button class=", "<button disabled class=")
        request.return_value = response(card + unavailable, "https://medoptica.by/search/?search=тонометр&limit=100")
        rows = SHOP_PARSERS["medoptica"]("тонометр")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["price"], "65.00")
        self.assertIn("product_id=1778", rows[0]["product_url"])
        self.assertEqual(rows[0]["img_url"], "https://medoptica.by/image/cache/tonometr.jpg")
        self.assertEqual(request.call_args.kwargs["params"], {"search": "тонометр", "limit": "100"})

    @patch("parsers.core.save_products", side_effect=list)
    @patch("parsers.core.requests.request")
    def test_santehboom(self, request, save):
        # The site renders both mobile and desktop currency labels in one price.
        card = '''<div class="product-card" data-product-id="6531542">
            <img src="/content/5/thumbs/1/42/15/6531542/lFMJQ21uM7.jpg">
            <h3><a class="product-card-title" href="/faucet/frap/f2249">Смеситель FRAP F2249</a></h3>
            <div class="product-card-price">247,05 <span class="d-md-none">р.</span><span class="d-none d-md-inline">руб.</span></div>
            <button class="js-add-product-to-cart"></button></div>'''
        unavailable = card.replace("6531542", "999").replace("f2249", "l2267").replace(
            'class="js-add-product-to-cart"', 'disabled aria-label="Товара нет в наличии"')
        url = "https://santehboom.by/search?term=смеситель"
        request.return_value = response(card + unavailable, url)
        rows = SHOP_PARSERS["santehboom"]("смеситель")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["price"], "247.05")
        self.assertEqual(rows[0]["product_url"], "https://santehboom.by/faucet/frap/f2249")
        self.assertFalse(getattr(rows, "incomplete", False))
        request.return_value = response(card + unavailable * 49, url)
        self.assertTrue(SHOP_PARSERS["santehboom"]("смеситель").incomplete)

    def test_catalog_integration(self):
        catalog = {category["id"]: {shop["id"] for shop in category["shops"]} for category in shop_catalog()}
        self.assertIn("medoptica", catalog["medical_equipment"])
        self.assertIn("santehboom", catalog["building_supplies"])

    @patch("parsers.offers.save_products", side_effect=list)
    def test_existing_detail_adapters_report_partial(self, save):
        from parsers.books_and_stationery import pars_penbox
        from parsers.building_supplies import pars_poolstore
        from parsers.medical_equipment import pars_medtehnika

        for module, pattern, paths, shop in [
            (pars_penbox, '<div class="sisea-result"><h3><a href="{url}">Sony</a></h3></div>',
             ["/first", "/second"], "penbox"),
            (pars_poolstore, '<a class="search-link" href="{url}">Sony</a>',
             ["/first", "/second"], "poolstore"),
            (pars_medtehnika, '<div class="s-article"><h3><a href="{url}">Sony</a></h3></div>',
             ["katalog/first.html", "katalog/second.html"], "medtehnika"),
        ]:
            with self.subTest(shop=shop):
                html = ''.join(pattern.format(url=path) for path in paths)

                def load(url):
                    if "second" in url:
                        raise requests.Timeout()
                    return Offer("Sony", 10, url)

                with patch.object(module.requests, "get", return_value=response(html, module.BASE)), \
                        patch.object(module, "product_offer", side_effect=load):
                    rows = SHOP_PARSERS[shop]("Sony")
                    self.assertEqual(len(rows), 1)
                    self.assertTrue(rows.incomplete)

    @patch("parsers.core.requests.request")
    def test_new_stores_through_search_handler_and_storage(self, request):
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from database import db_config as db
        import main
        engine = create_engine("sqlite://")
        self.addCleanup(engine.dispose)
        db.Base.metadata.create_all(engine)
        html = '<div class="product-thumb"><div class="product-name"><a href="/sonic">Sony</a></div>' \
               '<p class="price">50.00 р.</p><div class="cart"><button class="btn-general">В корзину</button></div></div>'
        request.return_value = response(html, "https://medoptica.by/search/?search=Sony&limit=100")
        with patch.object(db, "SessionLocal", sessionmaker(bind=engine)):
            result = main.find_stuff("Sony", "medoptica", True, 10)
            self.assertEqual(len(result.items), 1)
            item = result.items[0]
            self.assertEqual((item.title, item.shop, item.price), ("Sony", "medoptica", 50))
            self.assertIsNotNone(item.id)
            self.assertIsNotNone(item.revision)
            with db.SessionLocal() as session:
                self.assertEqual(session.query(db.Product).count(), 1)

    def test_registered_parsers_and_html_selectors(self):
        import inspect
        import sys
        import soupsieve
        from parsers.core import HtmlSearch

        for shop, parser in SHOP_PARSERS.items():
            with self.subTest(shop=shop):
                inspect.signature(parser).bind("example", True, 10)
        for name, module in list(sys.modules.items()):
            if not name.startswith("parsers."):
                continue
            config = getattr(module, "SEARCH", None)
            if isinstance(config, HtmlSearch):
                with self.subTest(module=name):
                    for field in ("cards", "title_link", "prices", "image", "title_text", "cents_selector",
                                  "ignore_price", "detail_image", "author_selector", "tag_selector", "brand_selector"):
                        value = getattr(config, field)
                        for selector in value if isinstance(value, tuple) else (value,):
                            if selector:
                                soupsieve.compile(selector)

    @patch("parsers.core.requests.request")
    def test_storefronts_via_api(self, request):
        import asyncio
        from urllib.parse import urlencode
        from sqlalchemy import create_engine
        from sqlalchemy.orm import sessionmaker
        from sqlalchemy.pool import StaticPool
        from database import db_config as db
        from test_grouping_api import api
        import main

        engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
        self.addCleanup(engine.dispose)
        db.Base.metadata.create_all(engine)
        local = sessionmaker(bind=engine)
        cases = [
            ("justmobile", "electronics", "Samsung", "term", "https://justmobile.by/search", 1317,
             """<div class="product-card" data-product-id="7382583"><img src="/content/5/thumbs/1/83/25/7382583/qjsMlWn8u8.jpg">
             <a class="product-card-title" href="/soundbar/samsung/samshwb450">Саундбар Samsung HW-B450</a>
             <div class="product-card-price">1 317,00 <span class="d-md-none">р.</span><span class="d-none d-md-inline">руб.</span></div>
             <button class="js-add-product-to-cart"></button></div>"""),
            ("moderno", "furniture", "диван", "s", "https://moderno.by/search", 1326,
             """<article class="js-product-miniature"><img class="front-image" data-src="/1635-home_default/divan.jpg">
             <h3 class="s_title_block"><a itemprop="url" href="/pryamye-divany/384-divan.html">Диван-кровать Визит-7 Milano 7412 Pepper Боннель</a></h3>
             <div class="product-price-and-shipping"><s>1500</s><span itemprop="price" content="1326">1 326 руб.</span></div></article>"""),
            ("almony", "building_supplies", "Hansgrohe", "q", "https://almony.by/search/", 485,
             """<div class="productTable"><a class="picture"><img src="/upload/resize_cache/a.webp"></a>
             <div class="productColText"><a class="name" href="/product/227160/">Смеситель для ванны Hansgrohe Vernis Blend 71440007 хром</a>
             <a class="price">485 руб. / шт</a><a class="addCart">В корзину</a></div></div>"""),
            ("medicalmarket", "medical_equipment", "кровать", "q", "https://medicalmarket.by/search/", 2950,
             """<div class="productTable"><a class="picture"><img src="/upload/bed.jpg"></a>
             <div class="productColText"><a class="name" href="/catalog/code5/bed/">Механическая кровать MET REMEKS</a>
             <a class="price">2&nbsp;950 руб.<span class="measure"> / шт</span></a><a class="addCart">В корзину</a></div></div>"""),
            ("semjaigraj", "kids", "мяч", "search", "https://www.semjaigraj.by/catalog", 9,
             """<div class="search-results products-wrapper list"><div class="product-wrapper">
             <img class="mg-product-image" src="/uploads/product/1200/1295/thumbs/70_s-vyemkoy-70-6017.jpg">
             <div class="product-name"><a href="/oborudovanie/myach">Тактильный шарик 70мм с выемками. Массажный мяч</a></div>
             <div class="product-price"><span class="product-old-price" style="display:none">0 BYN</span>9 BYN</div>
             <a class="addToCart product-buy">Купить</a></div></div>"""),
        ]
        catalog = {c["id"]: {s["id"] for s in c["shops"]} for c in shop_catalog()}
        with patch.object(db, "SessionLocal", local), patch.object(main, "SessionLocal", local):
            for shop, category, query, key, endpoint, price, card in cases:
                with self.subTest(shop=shop):
                    self.assertIn(shop, catalog[category])
                    request.reset_mock()
                    request.return_value = response(card, endpoint + "?" + urlencode({key: query}))
                    params = urlencode({"query": query, "shops": shop}).encode()
                    status, data = asyncio.run(api("GET", "/search/", query=params))
                    self.assertEqual(status, 200)
                    if shop == "justmobile":
                        # Non-JSON response to POST triggers the HTML fallback.
                        self.assertEqual(request.call_count, 2)
                        self.assertEqual(request.call_args_list[0].args, ("POST", endpoint))
                    else:
                        request.assert_called_once()
                    self.assertEqual(request.call_args.args, ("GET", endpoint))
                    params = {key: query}
                    if shop == "almony":
                        params["SORT_TO"] = "90"
                    self.assertEqual(request.call_args.kwargs["params"], params)
                    self.assertEqual(len(data["items"]), 1, data)
                    item = data["items"][0]
                    self.assertEqual((item["shop"], float(item["price"])), (shop, price))
                    with local() as session:
                        product = session.get(db.Product, item["id"])
                        self.assertTrue(product.img_url.startswith("https://"))
                        self.assertEqual(product.product_url, item["url"])

    @patch("parsers.core.save_products", side_effect=list)
    @patch("parsers.core.requests.request")
    def test_moderno_cap_and_almony_pagination(self, request, save):
        card = '''<article class="js-product-miniature"><h3 class="s_title_block">
            <a itemprop="url" href="/product">Диван Визит</a></h3>
            <div class="product-price-and-shipping"><span itemprop="price" content="1326"></span></div></article>'''
        request.return_value = response(card * 100, "https://moderno.by/search?s=диван")
        rows = SHOP_PARSERS["moderno"]("диван")
        self.assertTrue(rows.incomplete)
        self.assertEqual(len(rows), 1)
        card = '''<div class="productTable"><div class="productColText">
            <a class="name" href="/product/1/">Смеситель Hansgrohe</a>
            <a class="price">485 руб. / шт</a><a class="addCart">В корзину</a></div></div>'''
        url = "https://almony.by/search/?q=Hansgrohe"
        request.side_effect = [
            response(card + '<a href="?q=Hansgrohe&amp;PAGEN_2=2">2</a>', url),
            response(card.replace("/1/", "/2/") + card.replace("addCart", "disabled").replace("/1/", "/3/"),
                     url + "&PAGEN_2=2"),
        ]
        with patch("parsers.core.time.sleep"):
            rows = SHOP_PARSERS["almony"]("Hansgrohe")
        self.assertEqual(request.call_args.kwargs["params"], {"q": "Hansgrohe", "SORT_TO": "90", "PAGEN_2": 2})
        self.assertEqual(len(rows), 2)
        self.assertFalse(getattr(rows, "incomplete", False))
