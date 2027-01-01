"""One more independent series after a cooldown. Reuse earlier runs including errors."""
from concurrent.futures import ThreadPoolExecutor
from corpus import RAW, write
import recovered_sources as sources

if __name__ == '__main__':
    sources.folder = RAW/'net/revisit'
    sources.folder.mkdir(exist_ok=True)
    plan = {'texnomir':['Samsung','Apple iPhone 13'],
            'kseon':['принтер','HP'], 'naskidke':['чайник','холодильник']}
    with ThreadPoolExecutor(3) as pool:
        out=[r for rows in pool.map(sources.inspect,plan.items()) for r in rows]
    write('revisit.csv','shop query status error first_page kept detail',out)
    print([r[:6] for r in out])
