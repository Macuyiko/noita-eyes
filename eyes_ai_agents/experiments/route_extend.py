import route_safe as base
from pathlib import Path
import hashlib,json
q=Path(__file__)
original=base.wt.build
def strengthen(rows,d):
    f,card=original(rows,d)
    for h in range(83):
        reach={h}
        for t in range(max(map(len,rows))):
            if 1<len(reach)<=4:
                lits=[i+1 for i in sorted(reach)]
                for c in sorted({row[t] for row in rows if t<len(row)}):f.append([-card(h,c)]+lits)
            reach={(i-1)%83 for i in reach}|({82,d-1} if reach & {0,d} else set())
            if len(reach)>4:break
    return f,card
class Longer(base.Cadical195):
    def conf_budget(self,n):super().conf_budget(260000)
base.wt.build=strengthen
base.Cadical195=Longer
if __name__=='__main__':
    jobs=[(i,d,p) for p in (True,False) for i in range(2) for d in [1,8,9,10,11,12,14] if not(i and d in (11,12))]
    with base.ProcessPoolExecutor(12) as pool:out=list(pool.map(base.run,jobs))
    prior=q.with_name('route_scan.json')
    hashes=json.loads(prior.read_bytes())['hashes']
    for f in [q,prior]:hashes[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
    q.with_suffix('.json').write_text(json.dumps(dict(hashes=hashes,cap=260000,results=out,coordinates='raw start 0/1 to end'))+'\n')
