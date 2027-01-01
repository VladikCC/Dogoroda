"""Loopback real searches. Persist public product fields only."""
import gzip
import json
import os
from pathlib import Path
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

URL = 'http://127.0.0.1:' + os.environ['REVIEW_PORT'] + '/search/'
OUT = Path(__file__).parent
queries = {
    'vsedivany': ['диван', 'кресло'], 'mersi': ['диван','тахта','Экомебель тахта Алиса'],
    'belkniga': ['Пушкин','Сказки Пушкин А.С.','Гарри Поттер'], 'chitatel':['тетрадь','Биология. 8 класс.'],
    'beurerbelarus':['Тонометр плечевой Beurer','тонометр'], 'hobbygames':['Манчкин','Каркассон','Каркассон Башня'],
    'eurotechnika':['Индукционная панель Bosch','Микроволновая печь встраиваемая Bosch'],
    'magicgames':['PS5','игра PS5','игры для PS4'], 'santehall':['Комплект инсталляции GROHE Rapid SL'],
    '4mobile':['samsung'], 'mamashop':['коляска'], 'medoptica':['линзы'], 'musicshop':['Yamaha','Roland'],
    '3db':['Bambu'], 'mwi':['Creality','Bambu'], 'gefestshop':['6500','плита'], 'life':['Samsung'],
    'toptech':['Samsung'], 'kseon':['HP'], 'zasvetom':['люстра'], 'asusshop':['Vivobook'],
    'technobar':['iphone 16 128','iphone 16 розовый'], 'texnomir':['Samsung','Apple iPhone 13'],
    'justmobile':['iphone'], 'santehboom':['смеситель'], 'penbox':['ручки','Staedtler'],
    'tonometr':['манжета для тонометра'], 'oz':['Пушкин','Толстой','Пушкин. Избранная лирика с иллюстрациями'], 'igromaster':['Манчкин','10 Искривляние времени'],
    'veryby':['бумага'], 'officemag':['степлер до 20'], 'radiomarket':['Samsung','пульт Samsung','пульт LG'], 'sigmafoto':['sigma','объектив'], 'globalsound':['shure'], 'swisstime':['Longines','Tissot'], 'deal':['Замена дисплейного модуля iPhone 6 Plus'], 'tehnomir':['DJ63-00672D'], '1k':['холодильник атлант','часы casio','Casio G-Shock','фен dyson'], 'shopby':['bosch hbg536eb4'], 'nbparts':['Lenovo A5000. Тач','Lenovo A5000. Тач скрин 7", Black'], 'audiohifi':['Electronics'], 'netbox':['Xiaomi']
}

def collect(shop):
    for query in queries[shop]:
        start=time.perf_counter()
        data=dict(shop=shop,query=query)
        try:
            r=requests.get(URL,params=dict(shops=shop,query=query,preview='true'),timeout=75)
            data.update(status=r.status_code)
            result=r.json()
            data.update(failed=result.get('failed_shops'),limited=result.get('limited_shops'),
                        pages=result.get('next_pages'),items=[
                            [x[k] for k in ('title','price','price_kind','matches_query')] for x in result['items']])
        except Exception as e:
            data['error']=type(e).__name__
        data['seconds']=round(time.perf_counter()-start,3)
        print(shop,query,len(data.get('items',[])),data.get('failed'),data.get('error'),flush=True)
        with gzip.open(OUT/(sys.argv[1]+'.jsonl.gz'),'at') as f:
            f.write(json.dumps(data,ensure_ascii=False)+'\n')
        time.sleep(1)

if __name__=='__main__':
    registry={s['id'] for c in requests.get(URL+'shops').json() for s in c['shops']}
    print(len(registry),queries.keys()-registry,flush=True)
    with ThreadPoolExecutor(1) as pool:
        list(pool.map(collect, [s for s in sys.argv[2:] or queries if s in registry]))
