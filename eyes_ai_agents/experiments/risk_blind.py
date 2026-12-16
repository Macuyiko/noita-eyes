import risk_lazy_model as F
from column_orbit import *
from concurrent.futures import ProcessPoolExecutor
from copy import deepcopy
V=Path(__file__);J=V.with_name('risk_open.json')
jobs=[x for x in json.loads(J.read_bytes())['results'] if 'key'in x['result']]
def run(job):
    idx,control,small=job
    F.limits={k:(13 if small else 50 if k=='E1' else 25) for k in D}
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
    # No plant deck or permutation in initial phases. Use only the target schedule.
    a=list(range(83));b=a[:]
    rng=random.Random(2192+idx);rng.shuffle(a);rng.shuffle(b)
    for k,i in ev:
        j=a.index(D[k][i]);a[j],a[i]=a[i],a[j]
    F.src[0]=dict(job=[None,ev],key=[a,b,[]])
    s,search=F.build(0,free)
    r=search(control=False)
    s.delete()
    r.update(small=small,synthetic=control,events=ev,idx=idx,inputsha=sha(json.dumps(F.D).encode()))
    print(idx,control,r['status'],r['iterations'],r['positions'],r.get('conflicts'),flush=True)
    return r
if __name__=='__main__':
    with ProcessPoolExecutor(5) as ex:
        rec=list(ex.map(run,[(i,True,False) for i in [0,5,12]]+[(i,True,True) for i in [0,5,12]]+[(i,False,True) for i in range(len(jobs))]))
    V.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (V,C,J,F.P,F.J,V.with_name('column_orbit.py'),V.with_name('fresh_clock.py'))},coordinates='W1 E2 full, small = seven [0,13), large E1 [0,50) other six [0,25), raw0. 47 links and all 25 columns. No E1 ties.',cap=30000,bound=600,results=rec))+'\n')
