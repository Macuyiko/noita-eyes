from flip_support import *
from itertools import product
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def screen(job):
    cuts,policy=job
    e=w if policy!=61 else w|{('H3',28):o['H3',28]}
    sets=supports(data,e,cuts)
    assert bound(sets,37)
    result={'cuts':cuts,'masks':sets[:7],'closed60':bound(sets,60)}
    if policy!=3 or result['closed60']:return result
    seq=segments(e)
    touches=defaultdict(set)
    for k,(a,b) in e.items():
        touches[a].add(k);touches[b].add(k)
    opts=[[(a,t) for t in range(max([j for k,j in seq if k==a and j<i]+[0]),i)] for a,i in cuts]
    signs=[(-1)**sum(x==a for x,t in cuts[:i+1]) for i,(a,u) in enumerate(cuts)]
    viable=[];checked=0
    for events in product(*opts):
        a,b,c=events
        if not a<b<c or touches[a]^touches[b]^touches[c]:continue
        checked+=1
        if ok(data,e,cuts,signs,events):viable.append(events)
    result.update(checked=checked,viable=viable)
    return result
def main():
    files=[P.with_name(x+'.json') for x in ('flip_audit','flip_weak3','flip_third')]
    out={}
    with ProcessPoolExecutor(max_workers=6) as pool:
        for policy,f in zip((2,3,61),files):
            d=json.loads(f.read_bytes())
            patterns=d['weak'][2]['kept'] if policy==2 else d['triples']
            r=list(pool.map(screen,[(list(map(tuple,c)),policy) for c in patterns],chunksize=2))
            out[policy]=r
            print(policy,len(r),sum(v['closed60'] for v in r),sum(v.get('checked',0) for v in r),sum(len(v.get('viable',[])) for v in r),flush=True)
    P.with_suffix('.json').write_text(json.dumps(dict(results=out,windows=WINDOWS,coordinates='raw zero-based header-inclusive. Cuts at next tied endpoint, else panel length.',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [P,CORPUS,P.with_name('flip_support.py'),P.with_name('flip_cuts.py')]+files})))
if __name__=='__main__':main()
