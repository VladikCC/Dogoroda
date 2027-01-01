"""Use existing full DOM assertions on real API responses."""
import sys
import traceback
from browser import scenario,sync_playwright

suites = {
    'base': [
        (390,['4mobile'],'наушники',dict(load_pages=1)),
        (1366,['mamashop'],'шампунь',dict(load_pages=1)),
        (390,['interfoto','fotomagazin','fotomix'],'Canon EOS R7',dict(replace=True)),
        (1366,['interfoto','fotomagazin','fotomix'],'Canon EOS R7',{}),
        (390,['interfoto','fotomagazin'],'Canon EOS R7',{}),
        (390,['vsedivany'],'диван',{}),
        (1366,['mersi'],'тахта',dict(exact=True)),
        (390,['medoptica'],'линзы',{}),
        (1366,['kseon'],'HP',{}),
        (390,['gefestshop'],'6500',{}),
    ],
    'radio': [(390,['radiomarket'],'Samsung',{}),(1366,['radiomarket'],'пульт LG',{}),(390,['hobbygames'],'Каркассон Башня',{})],
    'books': [(390,['belkniga'],'Гарри Поттер',{}),(1366,['oz'],'Пушкин. Избранная лирика с иллюстрациями',{})],
    'retry': [(390,['1k'],'часы casio',{}),(1366,['1k'],'Casio G-Shock',{}),(390,['oz'],'Толстой',{}),(1366,['audiohifi'],'Electronics',{})],
    'changed': [
        (390,['magicgames'],'PS5',{}),
        (1366,['magicgames'],'игры PS5',dict(replace=True)),
        (1366,['eurotechnika'],'Индукционная панель Bosch',{}),
        (390,['eurotechnika'],'Микроволновая печь встраиваемая Bosch',{}),
        (1366,['mwi','3db'],'Creality',{}),
        (390,['sigmafoto'],'sigma',{}),
        (1366,['swisstime'],'Longines',{}),
        (390,['technobar'],'iPhone 16 128',{}),
        (1366,['hobbygames'],'Манчкин',{}),
        (390,['belkniga'],'Сказки Пушкин А.С.',{}),
        (1366,['beurerbelarus'],'Тонометр плечевой Beurer',{}),
        (390,['musicshop'],'Yamaha',{}),
        (1366,['mersi','vsedivany'],'диван',{}),
        (390,['interfoto','fotomagazin','fotomix'],'Canon EOS R7',{}),
        (1366,['life','toptech'],'Samsung',dict(replace=True)),
    ]
}
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for i,(width,shops,q,kwargs) in enumerate(suites[sys.argv[1]]):
        if len(sys.argv)>2 and str(i) not in sys.argv[2:]:
            continue
        try:
            scenario(browser,width,shops,q,sort=True,**kwargs)
        except Exception as e:
            print(i,shops,type(e).__name__,traceback.extract_tb(e.__traceback__)[1].lineno,file=sys.stderr,flush=True)
            for context in browser.contexts:
                context.close()
    browser.close()
