import json,sys
from hashlib import sha256
from pathlib import Path
from seeded_cover_active_trace import call,rng,shuffled,SRC,HERE

if __name__=='__main__':
    exe=Path(sys.argv[1]).resolve();seed=1569372806
    stream=rng(seed);rows=[shuffled(83,stream) for j in range(3)];root=shuffled(83,stream)
    corpus=json.loads(SRC.read_bytes())['full'];panels=[r[1:] for r in corpus.values()]
    results={}
    def test(width):
        if width not in results:
            results[width]=call(exe,[r[:width] for r in panels],root,rows,60,2,1000000000)
            print(width,results[width]['status'],results[width]['nodes'],flush=True)
        assert results[width]['status']!='unknown'
        return results[width]['status']=='fit'
    assert test(6)
    lo,hi=6,12
    while test(hi):
        lo,hi=hi,min(2*hi,max(map(len,panels)))
        assert hi>lo
    while hi-lo>1:
        mid=(lo+hi)//2
        if test(mid):lo=mid
        else:hi=mid
    tab=results[lo]['table']
    trace=[]
    for panel in panels:
        d=root.copy();i=0
        for label in panel:
            h=d.index(label)
            if tab[h]<0:break
            old=d.copy()
            for a,b in enumerate(rows[tab[h]]):d[b]=old[a]
            i+=1
        trace.append(i)
    assert min(trace)==lo
    rep=dict(seed=seed,maximum=lo,first_impossible_raw=hi,tests=results,fitted_key_lengths=dict(zip(corpus,trace)),scope='Nine panels raw1 onward, common fourth shuffled root, K60, three shuffle rows, <=2 dangerous bigrams. Retrospective exact maximum number of consecutive body cells on every panel.',
             hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (SRC,HERE/'pair_seed_calendar.py',HERE/'seeded_cover_active_trace.py',HERE/'seeded_cover_active_trace.c',HERE/'seeded_cover_layout_first.c',Path(__file__),exe)})
    Path(__file__).with_suffix('.json').write_text(json.dumps(rep,indent=1))

