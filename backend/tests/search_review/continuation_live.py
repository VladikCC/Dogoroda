"""Exercise automatic and manual loading against the running site."""
import os
from browser import scenario, sync_playwright

if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for w, shop, query in [(390, '4mobile', 'наушники'), (1366, 'mamashop', 'шампунь')]:
            os.environ['REVIEW_CAPTURE'] = 'pages-check'
            scenario(browser, w, [shop], query, sort=True, load_pages=1)
        browser.close()
