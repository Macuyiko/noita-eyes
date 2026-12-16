from late_guard import *
from column_orbit import cells,optional
R={k:D[k] for k in ('W1','E2')}
base=[(u,v) for u,v,_ in fixed]
def attempt(job):
 t,drop=job
 e=base+[(g[0],x) for i,g in cells.items() if i not in drop for x in g[1:]]
 result=solve((R,e,t,100000))
 result['drop']=drop
 return result
if __name__=='__main__':
    times=[*range(59,69),*range(89,99)]
    rec=[]
    with ProcessPoolExecutor(8) as ex:
        for d in range(4):
            out=list(ex.map(attempt,itertools.product(times,itertools.combinations(optional,d)),chunksize=12))
            print(d,Counter(z['status'] for z in out),[(z['trigger'],z['drop']) for z in out if z['status']=='SAT'][:10],flush=True)
            rec+=out
            if any(z['status']=='SAT' for z in out):break
    Q=Path(__file__)
    Q.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes()) for x in (P,Q,C,P.with_name('column_orbit.py'),P.with_name('fresh_clock.py'))},coordinates='zero-based raw, header inclusive, W1 E2 full, intact i W1 i and i+30 E2 i+5 and i+40',results=rec))+'\n')
