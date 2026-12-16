"""Enumerate endpoint-compatible words with a guarded fork and physical chart support."""
import hashlib
import json
from pathlib import Path
from pysat.solvers import Solver
from stutter_opening_layouts import CORPUS,ROWS,chart,fork,graph_screen,mark
from stutter_slot_support import build,supported
from stutter_start_phases import REC
from stutter_card18_joint import KEY

HERE=Path(__file__).parent
A,D,SIGNS=REC['case']
MID,FORK,END=REC['history']
DELTA=-D*pow(A,25,83)%83
START=KEY['start']


def census():
    _,req=fork(A,DELTA,1,MID,list(map(int,FORK)))
    maps,tr=chart(ROWS,A,D,SIGNS)
    sc=graph_screen(dict(enumerate(maps)),dict(enumerate(tr)),83)
    seq=ROWS['W1'][1:25]
    used=set(seq)|set(req)
    parts=sc['components']+[dict(forms={c:(1,0)},choices=[(z,1<<z) for z in range(83)]) for c in sc['unused'] if c in used]
    pool,cnf,heads,dom,choices,exactly=build(parts,req,A,DELTA)
    live=supported(cnf,choices)
    cnf.extend([[-x] for x,_ in choices if x not in live])
    dom={c:[(x,z) for x,z in ls if x in live] for c,ls in dom.items()}
    fixed={c:ls[0][1] for c,ls in dom.items() if len(ls)==1}
    initial=(0,0,0)
    for c,ls in req.items():
        if c in fixed:
            for p,k,b in ls:initial=mark(initial,(p*fixed[c]+k)%83,b,A,DELTA)
    allowed=[{END}]
    for _ in seq:allowed.append({(k-b*DELTA)*pow(A,-1,83)%83 for k in allowed[-1] for b in (0,1)})
    allowed.reverse()
    counts=[int(z==START) for z in range(83)]
    for _ in seq:
        new=[0]*83
        for z,n in enumerate(counts):
            for b in (0,1):new[(A*z+b*DELTA)%83]+=n
        counts=new
    leaves=0
    words=[]
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        gates={}
        def gate(c,p,k,b):
            key=c,p,k,b
            if key not in gates:
                v=pool.id();gates[key]=v
                for x,z in dom[c]:sat.add_clause([-v,-x,heads[b][(p*z+k)%83]])
            return gates[key]
        def dfs(i,k,state,w,pins):
            nonlocal leaves
            if k not in allowed[i]:return
            if i==len(seq):
                leaves+=1
                if sat.solve(assumptions=pins):words.append(w)
                return
            c=seq[i];p=pow(A,i,83)
            for b in (0,1):
                ext=state if c not in fixed else mark(state,(p*fixed[c]+k)%83,b,A,DELTA)
                if ext is not None:dfs(i+1,(A*k+b*DELTA)%83,ext,w+str(b),pins+[gate(c,p,k,b)])
        dfs(0,START,initial,'',[])
    k=START;known=''
    for i,c in enumerate(seq):
        h=(pow(A,i,83)*KEY['q'][str(c)]+k)%83
        b=KEY['heads'][str(h)]
        known+=str(b);k=(A*k+b*DELTA)%83
    assert known in words and k==END
    return dict(endpoint=counts[END],anchored=leaves,physical=len(words),known=known,words=words)


if __name__=='__main__':
    data=census()
    paths=[Path(__file__),CORPUS,HERE/'stutter_start_phases.json',HERE/'stutter_opening_layouts.json',HERE/'stutter_slot_support.py',HERE/'stutter_fork_cubes.py',HERE/'stutter_class_histories.py',HERE/'stutter_opening_backward.py']
    data.update(hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},coords='main raw1:25 and fork raw25:29, E2 raw25:34; all previously exposed')
    print({k:v for k,v in data.items() if k in ('endpoint','anchored','physical','known')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(data))
