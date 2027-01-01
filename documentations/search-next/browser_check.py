"""One Chromium, one tab at a time. Full site and production routes."""
import json
from pathlib import Path
from browser import scenario,sync_playwright

checks=[
    (390,'nbparts','Lenovo A5000. Тач',False),
    (1366,'nbparts','Lenovo A5000. Тач скрин 7", Black',False),
    (390,'nbparts','Lenovo A3300. Тач скрин',True),
    (1366,'nbparts','тачскрин для планшета Lenovo A5000',True),
    (390,'sigmafoto','sigma',True),
    (1366,'globalsound','shure',True),
    (390,'musicshop','Yamaha',True),
    (1366,'musicshop','Roland',False),
    (390,'swisstime','longines',True),
    (1366,'netbox','Xiaomi',True),
    (390,'interfoto fotomagazin fotomix','Canon EOS R7',True),
]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    try:
        for i,(width,shops,q,leader) in enumerate(checks):
            try:
                result=scenario(browser,width,shops.split(),q,sort=True,replace=i==10)
                assert result['api'] and bool(result['best'])==leader
                if i==10:
                    assert 3 in result['sizes']
            except Exception as e:
                with (Path(__file__).parent/'browser-errors.jsonl').open('a') as f:
                    print(json.dumps([i,type(e).__name__]),file=f)
                for context in browser.contexts:
                    context.close()
    finally:
        browser.close()
