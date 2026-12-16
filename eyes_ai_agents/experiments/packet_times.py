import packet_time_model as F
import late_common as L
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__)
F.ends={k:len(row) if k in ('W1','E2') else 0 for k,row in D.items()}
F.eq=[(u,v) for u,v,d in fixed]+[(g[0],x) for g in cells.values() for x in g[1:]]
def trial(events):
    old=F.src[0];x=deepcopy(old)
    try:
        ev=x['job'][1]=list(map(list,events))
        deck=x['key'][0];locked=set()
        for k,i in ev:
            if i==min(j for l,j in ev if l==k):
                c=D[k][i];j=deck.index(c)
                deck[i],deck[j]=deck[j],deck[i]
                locked.add(c)
        if not all(deck[i]==D[k][i] for k,i in ev if i==min(j for l,j in ev if l==k)):return dict(events=ev,status="root collision")
        F.src[0]=x
        s,ask=F.build(0,set(range(83))-locked)
        if events==(('E2',67),('W1',25),('W1',60)):assert ask({},True)['status']=='True'
        r=ask({},cap=10000);r.update(events=ev,stats=s.accum_stats())
        s.delete()
        return r
    finally:F.src[0]=old
if __name__=='__main__':
    pool=list(L.candidates(0))
    ok=[e for e in pool if L.preliminary(e,0)]
    rec=[]
    with ProcessPoolExecutor(6) as ex:
        for i,r in enumerate(ex.map(trial,ok)):
            rec.append(r)
            if i%40==39:print(i+1,Counter(x['status'] for x in rec),flush=True)
    print(Counter(x['status'] for x in rec))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,Path(F.__file__),F.J,V.with_name('late_common.py'),V.with_name('late_full.py'),V.with_name('late_guard.py'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive W1 E2 full, 47 weak plus all 25 columns. Three events.',pool=len(pool),cap=10000,results=rec))+'\n')
