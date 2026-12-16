from flip_support import *
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def screen(events):
    sets=supports(data,w,[],events)
    return dict(events=events,masks=sets[:7],closed60=bound(sets,60))
def main():
    src=P.with_name('flip_support_run.json')
    d=json.loads(src.read_bytes())['results']['3']
    events=[list(map(tuple,ev)) for v in d for ev in v.get('viable',[])]
    with ProcessPoolExecutor(max_workers=6) as pool:
        r=list(pool.map(screen,events,chunksize=8))
    print(len(r),sum(v['closed60'] for v in r),min(v['masks'][0].bit_count() for v in r))
    print(Counter(tuple(x[0] for x in v['events']) for v in r if not v['closed60']))
    P.with_suffix('.json').write_text(json.dumps(dict(results=r,windows=WINDOWS,coordinates='raw zero-based header-inclusive.',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [P,CORPUS,src,P.with_name('flip_support.py')]})))
if __name__=='__main__':main()
