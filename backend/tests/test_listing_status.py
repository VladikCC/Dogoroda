from unittest import TestCase
from bs4 import BeautifulSoup
from parsers.core import HtmlSearch, html_search_products
from parsers.medical_equipment.pars_beurerbelarus import SEARCH


class ListingStatusTest(TestCase):
    def item(self, status):
        html = f'<article><a href="/detail">Sony Alpha</a><i>460 р.</i>{status}</article>'
        shop = HtmlSearch('https://example.by/', 'q', 'article', 'a', 'i')
        return html_search_products('test',shop,'Sony',BeautifulSoup(html,'lxml'),shop.url,True,10)

    def test_out_of_stock(self):
        for s in ['Уведомить о наличии', 'Закончился', 'Нет в наличии', 'Товар закончился', 'Нет на складе', 'Снят с производства',
                  'Нет в наличии <button>Сообщить о поступлении</button>']:
            with self.subTest(s=s):
                self.assertEqual(self.item(f'<span>{s}</span>'), [])

    def test_order(self):
        for s in ['Нет в наличии <button>Под заказ</button>', 'Предзаказ', 'Наличие: под заказ',
                  'Скоро в наличии', 'Под заказ 2 дня']:
            with self.subTest(s=s):
                rows=self.item(f'<span>{s}</span>')
                self.assertEqual(rows[0]['facts']['price_kind'],'on_order')

    def test_stock_inquiry(self):
        for label in ('Наличие уточняйте','Уточнить наличие','Наличие: уточните','Уточните наличие у менеджера'):
            with self.subTest(label=label):
                self.assertEqual(self.item(f'<span>{label}</span>')[0]['facts']['price_kind'], 'check_stock')
        for label in ('Отсутствует','Товара временно нет в наличии','Нет в продаже'):
            self.assertFalse(self.item(f'<span>{label}</span>'))
        for label in ('Отсутствует блок питания','Пульт отсутствует','Уточнить наличие аксессуаров'):
            self.assertIsNone(self.item(f'<span>{label}</span>')[0]['facts'])

    def test_conflicting_regional_stock(self):
        rows = self.item('<span>Нет в наличии - Минск</span><span>В наличии - Брест</span>')
        self.assertEqual(rows[0]['facts']['price_kind'], 'check_stock')

    def test_stock_templates_and_descriptions(self):
        for s in ['Бонус предзаказа', '<span style="display: none;">Нет в наличии</span>',
                  '<div hidden><span>Под заказ</span></div>', '<span class="hidden">Снят с производства</span>',
                  '<div style="display:none"><b>Нет в наличии</b></div>Наличие: много',
                  'Если нет в наличии, уточняйте у менеджера', 'Поставка под заказ возможна в другом цвете']:
            with self.subTest(s=s):
                self.assertIsNone(self.item(s)[0]['facts'])

    def test_brand_confirmation(self):
        for slug,desc,expected in [('tonometr-beurer-bm28','',1),('bm28','Тонометр Beurer BM28',1),
                                  ('bm28','',0),('bm28','подходит для Beurer BM28',0)]:
            html=f"""<div class="catalog-item-card"><a class="item-title" href="/catalog/{slug}/">BM 28 Тонометр плечевой</a>
                <span class="catalog-item-price">176.58 руб.</span><p>{desc}</p><button>Под заказ</button></div>"""
            rows=html_search_products('beurerbelarus',SEARCH,'Тонометр плечевой Beurer',
                                      BeautifulSoup(html,'lxml'),SEARCH.url,True,10)
            self.assertEqual(len(rows),expected)
            if expected:
                self.assertEqual(rows[0]['facts'],{'brand':'Beurer','price_kind':'on_order'})

    def test_expansion_badge(self):
        from parsers.games.pars_hobbygames import SEARCH
        html="""<div class="product-card" data-product_id="3">
          <div class="product-tag">Дополнение</div><a class="product-card-title" href="/tower">Каркассон: Башня</a>
          <div class="product-card-price__current">54.00 р.</div></div>"""
        for query,want in [('Каркассон',0),('Каркассон Башня',1),('дополнение Каркассон',1)]:
            with self.subTest(query=query):
                result=html_search_products('test',SEARCH,query,BeautifulSoup(html,'lxml'),SEARCH.url,True,10)
                self.assertEqual(len(result),want)
                if want:
                    self.assertIn('дополнение',result[0]['title'].lower())

    def test_bymed_malformed_grid(self):
        from parsers.medical_equipment.pars_bymed import SEARCH
        def card(code,price):
            return f"""<div class="centerBoxContentsFeatured"><div class="product-col">
                <div class="prod-info"><a class="name" href="/product/{code}">Тонометр PIC {code}</a></div>
                <div class="price">{price}</div></div></div>"""
        html = f"""<table><tr><td id="column-left">{card('promo','9 руб.')}</td>
            <td id="column-center"><div id="products">{card('first','100 руб.')}</div>
            {card('second','120 руб.')}{card('empty','')}</td></tr></table>"""
        rows = html_search_products('bymed',SEARCH,'Тонометр PIC',BeautifulSoup(html,'lxml'),SEARCH.url,True,10)
        self.assertEqual([x['price'] for x in rows],['100','120'])
