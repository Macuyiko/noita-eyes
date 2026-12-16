import route_safe as base
from pathlib import Path
import hashlib,json
P=Path(__file__);original=base.wt.build
def test(job):
    start,d=job
    def narrow(rows,dist):
        f,card=original(rows,dist)
        prev=[1<<i for i in range(83)];seen={}
        for t in range(start,79):
            seen[t]=prev
            prev=[prev[(i+1)%83] if (i+1)%83 not in (0,d) else prev[0]|prev[d] for i in range(83)]
        def links(i,j):
            return {(a,b) for x,y in zip(seen[i],seen[j]) for a in range(83) if x>>a&1 for b in range(83) if y>>b&1 and b!=a}
        ok=links(48,78)&(links(26,27)|links(28,29))
        for a in range(83):
            f.append([-card(a,19)]+[card(b,13) for x,b in sorted(ok) if x==a])
            if not any(y==a for x,y in ok):f.append([-card(a,13)])
        return f,card
    base.wt.build=narrow
    return base.run((start,d,False))
if __name__=='__main__':
    with base.ProcessPoolExecutor(3) as pool:out=list(pool.map(test,[(0,6),(0,9),(1,9)]))
    files=[P,base.P,base.C,P.with_name('route_pair.json'),Path(base.wt.__file__)]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files},coordinates='all nine raw start 0/1 to end',results=out))+'\n')
