import risk_pair_model as F
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__);J=V.with_name('risk_pair.json')
F.ends['E1']=50
ties1=[*range(29,33),*range(37,50)]
F.eq+=[(('E1',t),('W1',t)) for t in ties1]
def run(job):
    row,t=job
    F.eq=[(u,v) for u,v,d in fixed]+[(g[0],x) for i,g in cells.items() for x in g[1:] if t is not None or x!=('E2',51)]
    F.eq+=[(('E1',i),('W1',i)) for i in [*range(1,25),*ties1]]
    x=F.src[0];old=deepcopy(x)
    try:
        ev=x['job'][1]=row['events']+([['E1',t]] if t is not None else [])
        x['key']=deepcopy(row['key'])
        deck=x['key'][0];locked=set()
        for k,i in ev:
            c=D[k][i];j=deck.index(c)
            deck[j],deck[i]=deck[i],deck[j];locked.add(c)
        if any(deck[i]!=D[k][i] for k,i in ev):return dict(events=ev,status='root collision')
        known={(k,j):(deck.index(c)-j)%83 for k,i in ev+([['E1',49]] if t is None else []) for j,c in enumerate(D[k][:i+1]) if c in locked}
        for u,v in F.eq:
            if u in known and v in known and known[u]!=known[v]:return dict(events=ev,status='root tie',conflict=[u,v])
        s,ask=F.build(0,set(range(83))-locked)
        r=ask({},cap=15000);r.update(events=ev,stats=s.accum_stats());s.delete()
        if 'key'in r:
            root,p,H=r['key'];M={};tr=[];fail={}
            for k,rr in D.items():
                b=root[:]
                for i,c in enumerate(rr):
                    h=b.index(c)
                    if h not in H:break
                    M[k,i]=h
                    if h==0 and i<F.ends[k]:tr.append([k,i])
                    b=b[1:]+b[:1] if h else [b[p.index(j)] for j in range(83)]
                else:i=len(rr)
                assert i>=F.ends[k];fail[k]=i
            assert sorted(tr)==sorted(ev) and all(M[u]==M[v] for u,v in F.eq)
            pairs=[(i,p[0] if not i else i-1) for i in H if (p[0] if not i else i-1) in H]
            assert pairs==[(M['E2',27],M['W1',28])]==[(M['E2',33],M['E2',29])]
            locked=sorted({root.index(D['E1'][i]) for i in [*range(1,25),*ties1]}) if t==0 else []
            assert all(p[i]==(i-1)%83 for i in locked)
            r.update(at51=M['E2',51],at46=M['W1',46],fail=fail,pairs=pairs,locked=locked,agreements=sum(j==(i-1)%83 for i,j in enumerate(p)))
        return r
    finally:F.src[0]=old
if __name__=='__main__':
    jobs=[(x,t) for t in [0,None] for x in json.loads(J.read_bytes())['results'] if 'key'in x]
    with ProcessPoolExecutor(6) as ex:
        rec=[]
        for i,r in enumerate(ex.map(run,jobs)):
            rec.append(r)
            if i%13==12:print(jobs[i][1],Counter(z['status'] for z in rec[-13:]),flush=True)
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,F.P,F.J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 full, raw0 start, E1 [0,50), stutter and opening tied; E1 raw0 trigger or no trigger dropping E2 51 only',cap=15000,results=rec))+'\n')
