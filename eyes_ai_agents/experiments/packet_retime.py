import next_free as F
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__)
def trial(t):
    old=F.src[0];x=deepcopy(old)
    try:
        ev=x['job'][1]
        if t is None:ev.remove(['W2',9])
        else:ev[ev.index(['W2',9])]=['W2',t]
        deck=x['key'][0];locked=set()
        for k,i in ev:
            if i==min(j for l,j in ev if l==k):
                c=D[k][i];j=deck.index(c)
                deck[i],deck[j]=deck[j],deck[i]
                locked.add(c)
        if not all(deck[i]==D[k][i] for k,i in ev if i==min(j for l,j in ev if l==k)):return dict(t=t,status="root collision")
        F.src[0]=x
        s,ask=F.build(0,set(range(83))-locked)
        if t==9:assert ask({},True)['status']=='True'
        r=ask({});r.update(t=t,events=ev,stats=s.accum_stats())
        s.delete()
        print(t,r['status'],r.get('key',[[],[None]*83])[1][67],flush=True)
        return r
    finally:F.src[0]=old
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:rec=list(ex.map(trial,[*range(25),None]))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,F.P,F.J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='raw zero-based header inclusive W1 E2 full, E1 [0,50), others [0,25). N2178 first schedule except W2 trigger.',cap=30000,results=rec))+'\n')
