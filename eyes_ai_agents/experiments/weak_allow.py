import weak_allow_model as F
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__)
def run(ev):
    a,b=ev
    x=F.src[0];old=deepcopy(x)
    try:
        x['job'][1]=[['W1',a],['W1',b]]
        deck=x['key'][0];c=D['W1'][a];j=deck.index(c)
        deck[j],deck[a]=deck[a],deck[j]
        s,ask=F.build(0,set(range(83))-{c})
        r=ask({},cap=30000);r['events']=ev;s.delete()
        if 'key' in r:
            root,p,H=r['key'];M={};fail={}
            for k,row in D.items():
                deck=root[:]
                for i,c in enumerate(row):
                    h=deck.index(c)
                    if h not in H:break
                    M[k,i]=h
                    deck=deck[1:]+deck[:1] if h else [deck[p.index(z)] for z in range(83)]
                else:i=len(row)
                fail[k]=i
            assert all(fail[k]==len(D[k]) for k in ('W1','E2'))
            assert all(M[u]==M[v] for u,v,d in fixed) and all(len({M[x] for x in g})==1 for g in cells.values())
            pairs=[(i,i-1) for i in H if i and i-1 in H]
            assert len(pairs)==2 and p[0] not in H
            assert set(pairs)=={(M['E2',12],M['W1',99]),(M['W1',88],M['E2',112])}
            r.update(fail=fail,pairs=pairs)
        print(ev,r['status'],r.get('pairs'),flush=True)
        return r
    finally:F.src[0]=old
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex:res=list(ex.map(run,itertools.product([25,26,27],[60,61])))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,F.P,F.J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 raw0 full, 47 links and all 25 columns. Only two forced pairs exempt.',cap=30000,results=res))+'\n')
