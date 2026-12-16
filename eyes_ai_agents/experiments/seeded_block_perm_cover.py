import hashlib
from itertools import combinations
import json
from pathlib import Path
import numpy as np
from pysat.solvers import Glucose4
from seeded_block_free_perms import edge,requirements,rows_for

HERE=Path(__file__).resolve().parent


def explain(req,base,B,H,mode):
    # A cell can use either entire permutation independent of the read head.
    with Glucose4() as sat:
        for k in range(2):
            for i in range(16):
                for ls in ([edge(k,i,j) for j in range(16)],[edge(k,j,i) for j in range(16)]):
                    sat.add_clause(ls)
                    for x,y in combinations(ls,2):sat.add_clause([-x,-y])
        if mode!='free':
            for j,h in enumerate(B):
                if H[h]:
                    for k in range(2):
                        for l in range(16):
                            if H[base[B[l]]]:sat.add_clause([5000+int(h) if k==0 else -(5000+int(h)),-edge(k,j,l)])
        guard=[]
        for i,(hs,rect) in enumerate(req):
            bit=600+i;active=2000+i;guard.append(active)
            if mode=='tied':
                sat.add_clause([-active,-bit]+[5000+h for h in hs])
                sat.add_clause([-active,bit]+[-(5000+h) for h in hs])
            for L,R in rect:
                for k in range(2):
                    sat.add_clause([-active,bit if k==0 else -bit]+[edge(k,l,r) for l in L for r in R])
        if sat.solve(assumptions=guard):return None
        core=list(sat.get_core())
        for lit in core.copy():
            smaller=[x for x in core if x!=lit]
            if not sat.solve(assumptions=smaller):core=smaller
        return sorted(x-2000 for x in core)


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full']
    prior=HERE/'seeded_block_joint_route.json';out=[]
    for r in json.loads(prior.read_bytes())['records']:
        root,base=map(np.array,rows_for(r['seed']));B=(r['offset']+np.arange(16))%83
        H=np.isin(np.arange(83),r['heads'])
        req=[];coords=[]
        for name,row in data.items():
            local=requirements([row],root,base,B,H,include_coords=True)
            for t,hs,rect in local:
                req.append((hs,rect));coords.append([name,t])
        core=explain(req,base,B,H,"tied")
        free=explain(req,base,B,H,"free")
        guard_only=explain(req,base,B,H,"guard")
        out.append(dict(seed=r['seed'],offset=r['offset'],free_cover=free is None,guard_cover=guard_only is None,core=None if core is None else [dict(coord=coords[i],rectangles=sorted(req[i][1])) for i in core]))
    files=[Path(__file__),source,prior,HERE/'seeded_block_free_perms.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=out,coords='raw0, previous exposure; no head-class ties in covering problem',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
    print([(r['seed'],len(r['core'])) for r in out if r['core']])


if __name__=='__main__':main()
