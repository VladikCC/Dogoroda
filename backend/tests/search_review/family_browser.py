"""Check eligibility, grouping, expansion and sorting on real catalogue results."""
import os
import time
from browser import scenario, sync_playwright


if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for width in (1366, 390):
            for name, shops, query in [
                ('music', ['musicshop'], 'Yamaha'),
                ('printers', ['3db', 'mwi'], 'Bambu'),
                ('stands', ['musicshop'], 'Roland'),
                ('filament', ['3db'], 'Creality'),
                ('baby', ['babylux'], 'cybex'),
                ('phone', ['ozon'], 'iphone'),
            ]:
                os.environ['REVIEW_CAPTURE'] = 'family-' + name
                scenario(browser, width, shops, query, sort=True)
                time.sleep(2)
        browser.close()
