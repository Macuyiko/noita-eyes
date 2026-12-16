from lag_dense import *
import time
file=Path(__file__)
def head(gaps):
    return [0]+list(itertools.accumulate(gaps))
def prefixes(depth,k=0):
    for gaps in itertools.product((2,3),repeat=depth):
        if k and sum(gaps)-2*depth>83-2*k:continue
        yield gaps
def scan(args):
    groups,cap=args
    sol,H=encode(base=1)
    for i in range(83):sol.add_clause([H[i],H[i-1],H[i-2]])
    d=[]
    for q in groups:
        sol.conf_budget(cap)
        st=sol.solve_limited(assumptions=[H[h] for h in head(q)])
        d.append((q,str(st)))
    sol.delete()
    return d
def run(depth,cap):
    start=time.monotonic()
    q=list(prefixes(depth))
    results=[]
    with ProcessPoolExecutor(max_workers=8)as ex:
        for d in ex.map(scan,[(q[i:i+64],cap)for i in range(0,len(q),64)]):
            results.extend(d)
    print(Counter(r for g,r in results),time.monotonic()-start)
    file.with_suffix('.json').write_text(json.dumps(results))
if __name__=='__main__':run(10,250)
