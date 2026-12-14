from . import SHOPS_BY_CATEGORY


CATEGORY_LABELS = {
    "electronics": "Электроника",
    "appliances": "Бытовая техника",
    "building_supplies": "Строительство и ремонт",
    "jewelry_and_watches": "Украшения и часы",
    "general_stores": "Универсальные магазины",
    "marketplaces": "Маркетплейсы",
    "books_and_stationery": "Книги и канцтовары",
    "kids": "Детские товары",
    "furniture": "Мебель",
    "games": "Игры",
    "photo_and_video": "Фото и видео",
    "music_and_audio": "Музыка и аудио",
    "medical_equipment": "Медицинская техника",
}

DEFAULT_SHOPS = {
    "1k", "21vek", "5element", "foxstore", "mts", "onliner", "shopby",
    "silaby", "xistore",
}

SHOP_LABELS = {
    "marketsveta": "www.marketsveta.by",
    "isu": "www.isu.by",
    "kushetkahome": "kushetka-home.by",
    "ami": "amihome.by (ami.by)",
    "bildshop": "bild-shop.by",
    "akshome": "www.akshome.by",
    "sigmafoto": "sigma-foto.by",
    "sdelaipokupki": "sdelai-pokupki.by",
    "poolstore": "pool-store.by",
    "officeton": "www.officeton.by",
    "newdesign": "new-design.by",
    "zhuzhu": "zhu-zhu.by",
    "vovka": "www.vovka.by",
    "stylegold": "www.stylegold.by",
    "store44": "store.4-4.by",
    "gefestshop": "gefest-shop.by",
    "magazingefest": "magazin-gefest.by",
    "tehnozorka": "tehno-zorka.by",
    "timeshop": "time-shop.by",
    "chitatel": "chitatel.by (uchitel.by)",
    "onliner": "Onliner",
    "ozon": "Ozon",
    "shopby": "Shop.by",
    "wildberries": "Wildberries",
    "beurerbelarus": "beurer-belarus.by",
    "hifi": "hi-fi.by",
    "totaltools": "total-tools.by",
    "21vek": "21vek",
    "5element": "5 элемент",
    "ashop": "a-shop.by",
    "naskidke": "на-скидке.бел",
    "prozakaz": "prozakaz.by (для юрлиц)",
    "silaby": "Электросила",
    "a1": "shop.a1.by",
    "asusshop": "asus-shop.by",
    "bystore": "by-store.by",
    "dns": "dns-shop.by",
    "ebrest": "e-brest.by",
    "foxstore": "Foxstore",
    "igadget": "i-gadget.by",
    "istore": "i-store.by",
    "life": "market.life.by",
    "mts": "МТС",
    "mystore": "my-store.by",
    "radiomarket": "radio-market.by",
    "ttech": "t-tech.by",
    "xcore": "x-core.by",
    "xistore": "Xistore",
}


def shop_catalog():
    return [
        {
            "id": category,
            "label": CATEGORY_LABELS.get(category, category),
            "shops": [
                {
                    "id": shop,
                    "label": SHOP_LABELS.get(shop, f"{shop}.by"),
                    "selected": shop in DEFAULT_SHOPS,
                }
                for shop in shops
            ],
        }
        for category, shops in sorted(
            SHOPS_BY_CATEGORY.items(),
            key=lambda entry: CATEGORY_LABELS.get(entry[0], entry[0]),
        )
        if shops
    ]
