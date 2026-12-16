import weak_allow_model as A,packet_time_model as B
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__);J=V.with_name('weak_cell.json');K=V.with_name('weak_allow.json')
def run(job):
    idx,a,b,skip,t=job
    F=B if skip else A
    F.ends=B.ends.copy()
    F.eq=[(u,v) for u,v,d in fixed]+[(('E1',i),('W1',i)) for i in [*range(29,33),*range(37,50)]]
    for i,g in cells.items():
        w=[x for j,x in enumerate(g) if (i,j)!=skip]
        F.eq.extend((w[0],x) for x in w[1:])
    x=F.src[idx];old=deepcopy(x)
    try:
        ev=x['job'][1]=[v for v in x['job'][1] if v[0] not in ('W1','E2')]+[['W1',a],['W1',b]]
        for z in ev:
            if z[0]=='W3' or (t and z[0] in ('E3','W2','W4','E4','E5') and z[1]<10):z[1]=t
        deck=x['key'][0]
        for k,i in ev:
            if i==min(t0 for l,t0 in ev if l==k):
                c=D[k][i];j=deck.index(c)
                deck[j],deck[i]=deck[i],deck[j]
        locked={D[k][i] for k,i in ev if i==min(t for l,t in ev if l==k)}
        if not all(deck[i]==D[k][i] for k,i in ev if i==min(t for l,t in ev if l==k)):return dict(job=job,status='root collision')
        s,ask=F.build(idx,set(range(83))-locked)
        r=ask({},cap=10000);r.update(job=job,events=ev);s.delete()
        if 'key' in r:
            root,p,H=r['key'];M={};fail={};seen=[]
            for k,row in D.items():
                deck=root[:]
                for i,c in enumerate(row):
                    h=deck.index(c)
                    if h not in H:break
                    M[k,i]=h
                    if h==0 and i<F.ends[k]:seen.append([k,i])
                    deck=deck[1:]+deck[:1] if h else [deck[p.index(z)] for z in range(83)]
                else:i=len(row)
                fail[k]=i
            assert sorted(seen)==sorted(ev)
            assert all(fail[k]>=F.ends[k] for k in D)
            assert all(M[u]==M[v] for u,v in F.eq)
            pairs=[(i,i-1) for i in H if i and i-1 in H]
            assert p[0] not in H
            assert set(pairs)==(set() if skip else {(M['E2',12],M['W1',99]),(M['W1',88],M['E2',112])})
            r.update(fail=fail,pairs=pairs)
        return r
    finally:F.src[idx]=old
if __name__=='__main__':
    jobs=[(i,*r['events'],None) for i in range(3) for r in json.loads(K.read_bytes())['results'] if 'key' in r]
    jobs+=[(i,*[t for k,t in r['events']],(r['omit'],r['j'])) for i in range(3) for r in json.loads(J.read_bytes())['results'] if 'key' in r]
    jobs=[(*j,t) for t in (0,3,4) for j in jobs]
    with ProcessPoolExecutor(6) as ex:
        res=[]
        for i,r in enumerate(ex.map(run,jobs)):
            res.append(r)
            if i%15==14:print(i+1,Counter(x['status'] for x in res[-15:]),flush=True)
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,A.P,B.P,A.J,J,K,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 full, E1 [0,50), six [0,25), raw zero based header inclusive. Three N2178 schedules with W3=0 or six first triggers jointly 3 or 4.',cap=10000,results=res))+'\n')
