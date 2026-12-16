import hashlib,itertools,json,random
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch
from pysat.solvers import Solver
import guard_path_back as back
import unknown_guard_arc as arc
here=back.here
fixture=here/"guard_layout_holdout.json"
layout=set(json.loads(fixture.read_bytes())["heads"])
panels={k:v for k,v in arc.rows.items() if k!="E5"}
class Captured(Exception):pass
def build(panels):
    data={}
    def make(*args):
        cls,h,r=arc.make(*args);data["h"]=h
        return cls,h,r
    def capture(name,bootstrap_with):
        data["cnf"]=bootstrap_with;raise Captured()
    with patch.object(back,"rows",panels),patch.object(arc,"rows",panels),patch.object(back,"make",make),patch.object(back,"Solver",capture):
        try:back.solve(1,137,1)
        except Captured:pass
    return data["cnf"],data["h"]

def coverage(lits,n=83):
    # Structural guard at ordinary sites i forbids reading i and i-1 together.
    # At 0 and 2, one of 1 and n-1 must be unreadable if the site is readable.
    forced={abs(l)-1:int(l>0) for l in lits}
    @lru_cache(None)
    def dp(i,prev,first,second,third):
        if i==n:
            valid=not ((first or third) and second and prev)
            return (int(valid),)
        ways=[0]*(n-i+1)
        for v in (0,1):
            if (i in forced and forced[i]!=v) or (i not in (0,2) and v and prev):continue
            nxt=dp(i+1,v,v if i==0 else first,v if i==1 else second,v if i==2 else third)
            for k,num in enumerate(nxt):ways[k+v]+=num
        return tuple(ways)
    return list(dp(0,0,0,0,0))
def control():
    for mask in ([],[1,-4],[2,4],[-3,5]):
        brute=[0]*10
        for seq in itertools.product((0,1),repeat=9):
            if not all(seq[abs(m)-1]==int(m>0) for m in mask):continue
            if all(not seq[i] or any(not seq[(j-1)%9] for j in ({0,2} if i in (0,2) else {i})) for i in range(9)):brute[sum(seq)]+=1
        assert brute==coverage(mask,9)
if __name__=="__main__":
    control();cnf,h=build(panels)
    assert h==list(range(1,84))
    pins=[v if i in layout else -v for i,v in enumerate(h)]
    cores=[];log=[]
    with Solver(name="cadical195",bootstrap_with=cnf) as sol:
        for mode,ass in [("readable",[p for p in pins if p>0]),("unreadable",[p for p in pins if p<0]),("mixed",pins)]:
            sol.conf_budget(300)
            verdict=sol.solve_limited(assumptions=ass)
            if verdict is not False:
                log.append((mode,verdict));continue
            core=sol.get_core()
            # Greedily try literal deletions; a capped attempt keeps its literal.
            for p in core.copy():
                if p not in core:continue
                test=[v for v in core if v!=p]
                sol.conf_budget(300)
                if sol.solve_limited(assumptions=test) is False:
                    core=sol.get_core() or []
            cores.append(dict(mode=mode,lits=core,coverage=coverage(core)))
            print(mode,core,sum(coverage(core)),coverage(core)[37],flush=True)
    total=coverage([])
    print("total",sum(total),total[37],flush=True)
    if cores:
        # Count exact union with inclusion-exclusion.
        union=[0]*len(total)
        for k in range(1,len(cores)+1):
            for subset in itertools.combinations(cores,k):
                lits=set(z for c in subset for z in c["lits"])
                for i,v in enumerate(coverage(lits)):union[i]+=(-1)**(k+1)*v
    else:union=[0]*len(total)
    (here/"guard_layout_core.json").write_text(json.dumps(dict(cores=cores,total=total,union=union,log=log,coords="raw1 shared reset; first eight bodies; literal +/- (slot+1); counts include empty layout at K=0",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (fixture,back.src,Path(__file__),Path(back.__file__),Path(arc.__file__))}),indent=2))
