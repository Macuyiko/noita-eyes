"""Enumerate backwards once for all origins of a fixed affine fork."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import hashlib
import json
from stutter_word_census import A,D,SIGNS,MID,FORK,END,DELTA,HERE,CORPUS,ROWS,chart,fork,graph_screen,build,supported
from stutter_opening_backward import mark
from pysat.solvers import Solver


def scan(suffix):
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
    inv=pow(A,-1,83)
    out=[[] for _ in range(83)]
    with Solver(name='cadical195',bootstrap_with=cnf) as sat:
        gates={}
        def dfs(i,k,state,w,pins):
            if i<0:
                if sat.solve(assumptions=pins):out[k].append(w)
                return
            # An unsatisfiable suffix cannot be repaired by prepending moves.
            if i in (3,7,11,15) and not sat.solve(assumptions=pins):return
            c=seq[i];p=pow(A,i,83)
            for b in ((suffix>>(23-i)&1,) if i>=20 else (0,1)):
                prev=(k-b*DELTA)*inv%83
                ext=state if c not in fixed else mark(state,(p*fixed[c]+prev)%83,b,A,DELTA)
                if ext is None:continue
                key=i,prev,b
                if key not in gates:
                    v=pool.id();gates[key]=v
                    for x,z in dom[c]:sat.add_clause([-v,-x,heads[b][(p*z+prev)%83]])
                dfs(i-1,prev,ext,w|(b<<(23-i)),pins+[gates[key]])
        dfs(23,END,initial,0,[])
    return out


if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=16) as pool:pieces=list(pool.map(scan,range(16)))
    words=[sorted(w for part in pieces for w in part[s]) for s in range(83)]
    prior=HERE/'stutter_word_census.json'
    assert words[1]==[int(w,2) for w in json.loads(prior.read_bytes())['words']]
    counts=list(map(len,words))
    print(sum(counts),sorted(enumerate(counts),key=lambda p:p[1])[:20],max(counts))
    files=[CORPUS,prior,HERE/'stutter_word_census.py',HERE/'stutter_slot_support.py',HERE/'stutter_opening_backward.py',__import__('pathlib').Path(__file__)]
    dest=files[-1].with_suffix('.json')
    dest.write_text(json.dumps(dict(counts=counts,words=words,coords='raw1:25 all possible entry phases, selected fork raw25:29 and E2 raw25:34; integer bit23 is first move',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}),separators=(',',':')))
