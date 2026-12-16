import risk_pair_model as F
from risk_minfork import jobs
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__);J=V.with_name('risk_pair.json')
def run(job):
    idx,k=job;row=jobs[idx];ev=row['events']
    F.ends={l:len(r) if l in ('W1','E2') else 8 if k=='E4' and l=='E4' else 12 if k=='W2' and l in ('W2','W3') else 0 for l,r in D.items()}
    F.src[0]=dict(job=[None,ev],key=row['key'])
    s,ask=F.build(0,set(range(83))-{D[l][i] for l,i in ev})
    ctl=ask({},cap=30000)
    out={}
    if ctl['status']=='True':
        order=list(range(83));random.Random(2192).shuffle(order)
        for i in order:
            q=ask({k:i},cap=10000)
            if 'key'in q:
                a,p,H=q['key'];M={};tr=[]
                for l,end in F.ends.items():
                    b=a[:]
                    for t,c in enumerate(D[l][:end]+([i] if l==k else [])):
                        h=b.index(c);M[l,t]=h
                        assert h in H
                        if h==0 and t<end:tr.append([l,t])
                        b=b[1:]+b[:1] if h else [b[p.index(j)] for j in range(83)]
                assert sorted(tr)==sorted(ev)
                assert all(M[u]==M[v] for u,v,d in fixed)
                assert all(len({M[x] for x in g})==1 for g in cells.values())
            out[i]=q
    print(idx,k,ctl['status'],Counter(x['status'] for x in out.values()),flush=True)
    s.delete()
    return dict(idx=idx,panel=k,control=ctl,results=[out[j] for j in range(len(out))])
if __name__=='__main__':
    with ProcessPoolExecutor(6) as ex:rec=list(ex.map(run,itertools.product(range(len(jobs)),['E4','W2'])))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,F.P,F.J,V.with_name('risk_minfork.py'),V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 full, separate E4 ordinary raw [0,8) then probe raw8, W2 W3 ordinary raw [0,12) then W2 raw12 probe. Probe may trigger.',cap=10000,seed=2192,results=rec))+'\n')
