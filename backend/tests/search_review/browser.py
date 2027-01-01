"""Use the live local site and record only aggregate browser observations."""
from collections import Counter
import json
import os
import re
import sys
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from corpus import OUT, RAW


def scenario(browser, width, shops, query, exact=False, replace=False, used=False, sort=False, load_pages=0):
    page = browser.new_page(locale=os.environ.get('REVIEW_LOCALE', 'ru-RU'), viewport={'width': width, 'height': 850}, reduced_motion='reduce')
    page.set_default_timeout(12000)
    responses, errors = [], []
    page.on('response', lambda r: responses.append(r) if urlsplit(r.url).path in ('/search/', '/search/group') else None)
    page.on('pageerror', lambda e: errors.append(type(e).__name__))
    port = int(os.environ.get('REVIEW_PORT', 18549))
    page.goto(f'http://127.0.0.1:{port}/', wait_until='domcontentloaded')
    page.wait_for_selector('input[name=shops]', state='attached')
    page.click('#shops')
    count = page.locator('input[name=shops]:enabled').count()
    for box in page.locator('#marketplaces input[name=shops]').all():
        if box.is_checked() != (box.get_attribute('value') in shops):
            box.locator('..').click()
    if used:
        page.locator('#kufar-used').locator('..').click()
    for box in page.locator('#shop-categories button').all():
        panel = page.locator('#'+box.get_attribute('aria-controls'))
        if not panel.locator('input:checked').count() and not any(panel.locator(f'input[value="{s}"]').count() for s in shops):
            continue
        box.click()
        if panel.locator('input:checked').count():
            if panel.locator('input:enabled:not(:checked)').count():
                box.click()
            box.click()
            assert not panel.locator('input:checked').count()
        for shop in shops:
            label = panel.locator('label').filter(has=page.locator(f'input[value="{shop}"]'))
            if label.count():
                label.click()
    assert set(page.locator('input[name=shops]:checked').evaluate_all('xs=>xs.map(x=>x.value)')) == set(shops)
    page.click('#shops')
    if exact:
        page.click('#parameters')
        page.locator('label').filter(has=page.locator('[name=fuzzy-search]')).first.click()
        assert page.is_disabled('#similarity')
        page.click('#parameters')
    if replace:
        page.fill('#query','степлер')
        page.press('#query','Enter')
        page.wait_for_timeout(80)
        responses.clear()
    page.evaluate("""() => {
        window.counts = []
        const grid = document.querySelector('#results')
        new MutationObserver(() => counts.push(grid.querySelectorAll('a').length))
            .observe(grid, {childList:true, subtree:true})
    }""")
    page.fill('#query', query)
    page.press('#query','Enter')
    page.wait_for_function('()=>!document.querySelector("#loading").hidden || document.querySelector("#results a")')
    page.wait_for_function('()=>document.querySelector("#loading").hidden',timeout=90000)
    clicks = 0
    for _ in range(load_pages):
        button = page.locator('#load-pages')
        if not button.is_visible():
            break
        button.click()
        clicks += 1
        page.wait_for_function('()=>!document.querySelector("#load-pages").disabled',timeout=90000)
    expected, groups, failed, unresolved = [], [], [], []
    for r in responses:
        if not r.ok:
            failed.append(r.status)
            continue
        d = r.json()
        if 'featured' in d:
            assert r.request.post_data_json['strict_variants'] is True
            groups = d['featured']
            unresolved = d['unresolved_ids']
        else:
            expected.extend(d['items'])
            failed.extend(d.get('failed_shops',[]))
    if load_pages:
        # A shop may repeat an offer across page boundaries. The site keeps
        # the first revision. Check the rendered multiplicity independently.
        unique = {}
        for item in expected:
            unique.setdefault(item['id'] or item['url'], item)
        duplicates = len(expected) - len(unique)
        expected = list(unique.values())
    actual = page.locator('#results a').evaluate_all('xs=>xs.map(x=>[x.title,x.getAttribute("href")])')
    if os.environ.get('REVIEW_CAPTURE') and 'kufar' not in shops:
        import gzip
        folder = RAW/'net'/os.environ['REVIEW_CAPTURE']
        folder.mkdir(exist_ok=True)
        with gzip.open(folder/f"{width}-{'-'.join(shops)}.json.gz",'wt') as f:
            data = [[r['id'],r['title'],r['price'],urlsplit(r['url']).path,r['shop'],r['price_kind'],
                     r['condition'],r['matches_query']] for r in expected]
            json.dump([query,data,groups,failed],f,ensure_ascii=False)
    assert not any(i['matches_query'] for i in expected if i['price_kind'] in ('check_stock','on_order'))
    equal = Counter(map(tuple, actual)) == Counter((i['title'],i['url']) for i in expected)
    prices = page.locator('#results > .card, #results > .featured-results > .stack').evaluate_all('xs=>xs.map(x=>x.querySelector("strong").textContent)')
    values = [int(re.sub('[^0-9]', '', p)) for p in prices]
    eligible = [round(float(i['price'])*100) for i in expected if i['matches_query']]
    if eligible:
        assert min(eligible) == values[0]
    heads = page.locator('#results .stack').count()
    disorder = 0
    for part in (values[int(bool(eligible)):heads],values[heads:]):
        disorder += sum(a>b for a,b in zip(part,part[1:]))
    cards = page.locator('#results .card').evaluate_all("""xs => xs.map(x =>
        [x.querySelector("a").title,x.querySelector("strong").textContent.replace(/[^0-9]/g, ""),
         x.querySelector("strong").dataset.lang])""")
    kinds = {'on_order':'priceOnOrder', 'from':'priceFrom', 'catalog_min':'priceFrom', 'check_stock':'priceCheckStock'}
    assert Counter((t,int(p),k) for t,p,k in cards) == Counter(
        (i['title'],round(float(i['price'])*100),kinds.get(i['price_kind'],'price')) for i in expected)
    if 'areada' in shops and query=='забор':
        lang = page.locator('html').get_attribute('lang')
        section, sheet = {'ru': ('секция','карта'), 'en': ('section','sheet'), 'be': ('секцыя','карта')}[lang]
        assert sum(section in text for text in prices) == 1 and sum(sheet in text for text in prices) == 3, prices
    assert len({i['id'] for i in expected}) == len(expected)
    status = page.locator('#search-message').get_attribute('data-lang')
    if failed:
        assert status == 'shopsFailed'
    elif not expected:
        assert status == 'noResults'
    more = page.locator('#results button.more')
    sizes = [g['offers_count'] for g in groups if g['offers_count']>1]
    assert len(sizes) == more.count()
    by_id = {i['id']: i for i in expected}
    for index in range(len(sizes)):
        trigger = more.nth(index)
        trigger.click()
        page.wait_for_selector('.variants:not([inert])')
        stack = page.locator('.stack:has(.variants:not([inert]))')
        urls = stack.locator('a').evaluate_all('xs=>xs.map(x=>x.getAttribute("href"))')
        assert any(urls == [by_id[i]['url'] for i in [g['best_offer_id'], *g['other_offer_ids']]]
                   for g in groups if g['offers_count'] >= 3)
        assert stack.locator('.variants .card').evaluate_all(
            'xs=>xs.every(x=>x.getBoundingClientRect().left>=-1 && x.getBoundingClientRect().right<=innerWidth+1)')
        page.keyboard.press('Escape')
        assert trigger.get_attribute('aria-expanded') == 'false'
    if set(shops)=={'btbu','ucenenka'}:
        assert expected and not eligible and not sizes
        assert all('уточните состояние' in text for text in prices)
    if shops == ['100nout']:
        if query.casefold()=='iphone':
            assert any('обмен' in price for price in prices), (len(expected),failed,status)
        assert sum('обмен' in price for price in prices) == sum(i.get('condition')=='exchange' for i in expected)
        assert not any(i['matches_query'] for i in expected if i.get('condition')=='exchange')
    if 'kufar' in shops:
        assert all(i['condition'] in (('new','used') if used else ('new',)) for i in expected)
        assert not any(i['matches_query'] for i in expected if i['condition']=='used')
        assert any(('kufar_used=true' in r.url)==used for r in responses if 'shops=kufar' in r.url)
    if sort and expected:
        for mode in ('price-asc','price-desc','title','shop','default'):
            page.click('#sort-results')
            page.click(f'#sort-options [value="{mode}"]')
            assert page.locator('#results a').count()==len(expected)
            current = page.locator('#results a').evaluate_all('xs=>xs.map(x=>[x.title,x.getAttribute("href")])')
            assert Counter(map(tuple,current))==Counter(map(tuple,actual))
            if mode=='default':
                assert current==actual and more.count()==len(sizes)
                break
            assert not more.count()
            assert page.locator('#results > .card').evaluate_all("""(cards,mode)=>{
                const key = x => mode.startsWith("price")
                  ? Number(x.querySelector("strong").textContent.replace(/[^0-9]/g, ""))
                  : x.querySelector(mode==="shop"?".shop":"a").textContent
                const values=cards.map(key)
                const cmp=new Intl.Collator(document.documentElement.lang,{numeric:true,sensitivity:"base"})
                return values.every((v,i)=>!i || (mode.startsWith("price")
                  ? (v-values[i-1])*(mode==="price-desc"?-1:1)>=0 : cmp.compare(values[i-1],v)<=0))
            }""",mode),mode
    row = dict(used=used,sorted=sort and bool(expected),conditions=dict(Counter(i['condition'] or '-' for i in expected)),locale=page.locator('html').get_attribute('lang'),width=width, catalog=count, query=query, shops=shops, exact=exact, replace=replace,
               failed=failed, errors=errors, api=len(expected), dom=len(actual), equal=equal, sizes=sizes,
               inversions=disorder, overflow=page.evaluate('document.documentElement.scrollWidth>innerWidth'),
               counts=page.evaluate('Array.from(new Set(counts))'), status=status, unresolved=len(unresolved),
               prices=dict(Counter(k for _,_,k in cards)), best=min(eligible, default=None))
    if load_pages:
        row.update(clicks=clicks, repeated=duplicates, more_pages=button.is_visible())
    print(json.dumps(row, ensure_ascii=False),flush=True)
    assert equal and not disorder and not errors and not row['overflow'] and not unresolved
    page.close()
    return row


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for w in [1366,390]:
            if '--camera' in sys.argv:
                for shops in (['interfoto','fotomagazin','fotomix'], ['interfoto','fotomagazin']):
                    os.environ['REVIEW_CAPTURE'] = 'camera-' + str(len(shops))
                    scenario(browser,w,shops,'Canon EOS RP',sort=True)
                continue
            if '--conditions' in sys.argv:
                for shops,q in [(['btbu','ucenenka'],'Bosch'), (['btbu','ucenenka','brestonline'],'Bosch'),
                                (['naskidke'],'пылесос'), (['multimart','deal','foxstore','mirpk'],'LS27D604UAIXCI')]:
                    result = scenario(browser,w,shops,q,sort=True)
                    if not set(shops) - {'btbu','ucenenka','naskidke'}:
                        assert result['best'] is None and not result['sizes']
                continue
            if '--measurements' in sys.argv:
                for shops,q in [(['officetonmarket'],'EDL238104'),(['7d','babylux'],'Cybex'),
                                (['gamestore','mydevice'],'PlayStation'),(['musicpro','muz'],'Yamaha'),
                                (['multimart','deal','foxstore','mirpk'],'LS27D604UAIXCI')]:
                    scenario(browser,w,shops,q,sort=True)
                continue
            if '--followup' in sys.argv:
                for shops,q in [(['hobbygames'],'Манчкин'),(['towntoys'],'конструктор'),
                                (['officetonmarket'],'бумага'),(['time'],'серьги'),(['musicpro'],'yamaha'),
                                (['tempus'],'casio'),(['fotera'],'Sony Alpha'),(['gefestshop'],'6100'),
                                (['multimart','deal','foxstore','mirpk'],'LS27D604UAIXCI')]:
                    scenario(browser,w,shops,q,sort=True)
                continue
            if '--stock' in sys.argv:
                for shops,q in [(['eurotechnika'],'Индукционная панель Bosch'),(['medprostor'],'тонометр'),
                                (['mydevice'],'playstation'),(['gefestshop'],'6100'),(['office'],'Степлер Attache Economy')]:
                    scenario(browser,w,shops,q,sort=True)
                continue
            if '--pages' in sys.argv:
                for shops,q in [(['224'],'ryzen'),(['amd'],'Ryzen'),(['aksamit'],'диван'),
                                (['bymed'],'щиток'),(['hobbygames'],'Каркассон'),
                                ('224 texnomir xcore ram mirpk ultra e2 server'.split(),'samsung')]:
                    scenario(browser,w,shops,q,sort=True)
                continue
            if '--revision' in sys.argv:
                scenario(browser,w,['bymed'],'Тонометр автоматический PIC',sort=True)
                scenario(browser,w,['multimart','deal','foxstore','mirpk'],'LS27D604UAIXCI',sort=True)
                scenario(browser,w,['kufar'],'iphone 15',sort=True)
                scenario(browser,w,['kufar'],'iphone 15',used=True,sort=True)
                scenario(browser,w,['kufar'],'велосипед',used=True)
                scenario(browser,w,['delovoy'],'ручка',True,True,sort=True)
                continue
            if '--identities' in sys.argv:
                for shops, q in [(['hobbygames'],'Каркассон'), (['tehnomir'],'Indesit'),
                                 (['gamestore','mydevice'],'xbox'),
                                 ('224 texnomir xcore ram mirpk ultra e2 server'.split(),'samsung'),
                                 (['multimart','deal','foxstore','mirpk'],'LS27D604UAIXCI')]:
                    scenario(browser,w,shops,q)
                continue
            if '--availability' in sys.argv:
                for shops, q in [(['beurerbelarus'],'Тонометр плечевой Beurer'), (['4play'],'playstation'),
                                 (['tehnomir'],'Indesit'), (['rtk','gtx','mypc'],'Samsung'),
                                 (['gamestore','mydevice'],'xbox'), (['isu'],'игра'),
                                 (['holodilnik'],'Холодильник Atlant ХМ-6025-060'),
                                 (['officetonmarket'],'степлер')]:
                    scenario(browser,w,shops,q)
                continue
            if '--onliner' in sys.argv:
                for query in ('чехол iphone 16', 'iphone 16', 'samsung'):
                    result = scenario(browser, w, ['onliner'], query)
                    assert result['api'] > 10 and bool(result['failed']) == (query == 'samsung')
                continue
            if '--woo' in sys.argv:
                assert scenario(browser,w,['mersi'],'тахта')['api'] > 1
                assert scenario(browser,w,['100nout'],'iphone')['api'] > 15
                continue
            if '--catalog' in sys.argv:
                for shops, query in [(['mersi'], 'диван'), (['belkniga'],'Пушкин'),
                                     (['belkniga'],'Туве Янссон'), (['mersi'],'Манзано')]:
                    result = scenario(browser, w, shops, query)
                    assert result['api'] and not result['failed']
                continue
            if '--strict' in sys.argv:
                assert not scenario(browser,w,['naskidke'],'пылесос')['api']
                scenario(browser,w,['btbu','ucenenka'],'Bosch')
                scenario(browser,w,['zmfshop'],'Мия сп место')
                scenario(browser,w,['silaby'],'VCC8835V37/XEV')
                scenario(browser,w,['areada'],'забор')
                scenario(browser,w,['mts','21vek','newton','tehnobars'],'iphone 16')
                continue
            if '--units' in sys.argv:
                scenario(browser,w,['areada'],'забор')
                continue
            if '--more' in sys.argv:
                scenario(browser,w,['asusshop','zasvetom','kseon'],'Vivobook')
                scenario(browser,w,['vsedivany'],'диван')
                scenario(browser,w,['vsedivany'],'Электромагнит Z60646')
                continue
            scenario(browser,w,['delovoy'],'ручка',True,True)
            scenario(browser,w,'e2 server xcore ultra ladybug masterdom ram'.split(),'samsung')
        browser.close()
