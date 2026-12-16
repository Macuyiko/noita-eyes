import risk_pair_model as F
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__);J=V.with_name('risk_pair.json')
jobs=[r for r in json.loads(J.read_bytes())['results'] if 'key'in r]
def fit(job):
    idx,subset,stop=job;k=t=None
    row=jobs[idx];ev=deepcopy(row['events'])
    if k:ev.append([k,t])
    F.ends={l:len(r) if l in ('W1','E2') else stop if l in subset else 0 for l,r in D.items()}
    key=deepcopy(row['key'])
    F.src[0]=dict(job=[None,ev],key=key)
    deck=key[0];locked=set()
    out=dict(subset=subset,idx=idx,stop=stop,events=ev)
    for l,i in ev:
        c=D[l][i];j=deck.index(c)
        deck[j],deck[i]=deck[i],deck[j];locked.add(c)
    if any(deck[i]!=D[l][i] for l,i in ev):return dict(out,status='collision')
    known={(l,j):(deck.index(c)-j)%83 for l,r in D.items() for j,c in enumerate(r[:min([F.ends[l]]+[i+1 for z,i in ev if z==l])]) if c in locked}
    if any(u in known and v in known and known[u]!=known[v] for u,v in F.eq):return dict(out,status='conflict')
    s,ask=F.build(0,set(range(83))-locked)
    r=ask({},cap=10000);s.delete()
    if 'key'in r:
        a,p,H=r['key'];h={};tr=[];fail={}
        for l,rr in D.items():
            b=a[:]
            for i,c in enumerate(rr):
                v=b.index(c)
                if v not in H:break
                h[l,i]=v
                if i<F.ends[l] and v==0:tr.append([l,i])
                b=b[1:]+b[:1] if v else [b[p.index(j)] for j in range(83)]
            else:i=len(rr)
            assert i>=F.ends[l];fail[l]=i
        assert sorted(tr)==sorted(ev) and all(h[u]==h[v] for u,v in F.eq)
        pairs=[(i,p[0] if not i else i-1) for i in H if (p[0] if not i else i-1) in H]
        assert pairs==[(h['E2',27],h['W1',28])]
        r.update(fail=fail,pairs=pairs)
    return dict(out,**r)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as ex:
        rec=[]
        for subset,stop in [(['E4'],9),(['W2','W3'],13),(['W3'],12),(['E4'],8),(['W2','W3','E4'],8)]:
            batch=list(ex.map(fit,[(i,subset,stop) for i in range(len(jobs))]));rec+=batch
            print(subset,stop,Counter(r['status'] for r in batch),flush=True)
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,F.P,F.J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 full, selected panels raw0 [0,stop) entirely ordinary, 47 links and all 25 columns.',cap=10000,results=rec))+chr(10))

