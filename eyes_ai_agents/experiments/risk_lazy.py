import risk_lazy_model as F
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__);J=V.with_name('risk_open.json')
jobs=[x for x in json.loads(J.read_bytes())['results'] if 'key'in x['result']]
def run(job):
    idx,control=job
    x=jobs[idx];ev=x['events'];key=x['result']['key']
    F.src[0]=dict(job=[None,ev],key=key)
    F.D=deepcopy(D)
    root,p,H=key
    if control:
        for k,r in F.D.items():
            if k in ('W1','E2'):continue
            b=root[:];t0=x['result']['first'][k]
            for i in range(F.limits[k]):
                if i>t0:r[i]=b[0 if (i-t0)%8==0 else H[1+(i+idx)%(len(H)-1)]]
                h=b.index(r[i]);assert h in H
                b=b[1:]+b[:1] if h else [b[p.index(j)] for j in range(83)]
    free=set(range(83))-{D[k][i] for k,i in ev}
    s,search=F.build(0,free)
    r=search(control=control)
    s.delete()
    r.update(events=ev,idx=idx,inputsha=sha(json.dumps(F.D).encode()))
    print(idx,control,r['status'],r['iterations'],r['positions'],r.get('conflicts'),flush=True)
    return r
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        ctl=list(ex.map(run,[(i,True) for i in (0,5,12)]))
        assert all(r['status']=='True' for r in ctl)
        rec=list(ex.map(run,[(i,False) for i in range(len(jobs))]))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,F.P,F.J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 full, E1 [0,50), other six [0,25), raw0 header inclusive. 47 links and all 25 columns. No E1 ties.',cap=30000,bound=600,controls=ctl,results=rec))+'\n')
