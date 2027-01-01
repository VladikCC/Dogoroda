"""One real failed search and a recovery. No routing or replacement responses."""
import json
import os
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    try:
        page = browser.new_page(reduced_motion="reduce", viewport=dict(width=390, height=800))
        page.goto("http://127.0.0.1:" + os.environ["REVIEW_PORT"] + "/", wait_until="domcontentloaded")
        page.wait_for_selector('input[value="oz"]', state='attached')
        page.eval_on_selector_all('input[name=shops]', """xs => xs.forEach(x=>{
            if (x.checked !== (x.value==='oz')) x.click()
        })""")
        assert page.eval_on_selector_all('input[name=shops]:checked','xs=>xs.map(x=>x.value)') == ['oz']
        for offline,query in [(True, 'Толстой'), (False, 'Пушкин. Избранная лирика с иллюстрациями')]:
            page.context.set_offline(offline)
            page.fill('#query', query)
            page.press('#query','Enter')
            page.wait_for_function('()=>!document.querySelector("#loading").hidden || document.querySelector("#search-message").dataset.lang === "shopsFailed" || document.querySelector("#results a")')
            page.wait_for_function('()=>document.querySelector("#loading").hidden',timeout=65000)
            state = page.locator('#search-message').get_attribute('data-lang')
            count = page.locator('#results a').count()
            print(json.dumps(dict(offline=offline,status=state,cards=count)),flush=True)
            if offline:
                assert state == 'shopsFailed' and count == 0
            else:
                assert state != 'shopsFailed' and count
    finally:
        browser.close()
