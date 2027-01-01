"""Small live rerun for changed sources and ranking."""
import os
from browser import scenario, sync_playwright

checks = [
    ('medoptica', 'тонометр'), ('medicalmarket', 'кровать'),
    ('semjaigraj', 'мяч'), ('moderno', 'диван'), ('justmobile', 'Samsung'),
    ('santehboom', 'смеситель'), ('almony', 'Hansgrohe'),
    ('3db mwi', 'Bambu'), ('3db', 'Creality'), ('musicshop', 'Yamaha'),
    ('multimart deal foxstore mirpk', 'LS27D604UAIXCI'),
    ('musicshop', 'Roland'),
]
if __name__ == '__main__':
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        for w in (1366, 390):
            for i, (shops, q) in enumerate(checks):
                os.environ['REVIEW_CAPTURE'] = 'updated-' + str(i)
                scenario(browser, w, shops.split(), q, sort=True)
        browser.close()
