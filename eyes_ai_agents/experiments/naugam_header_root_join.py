"""Join root relations, then block physical read failures by their root dependencies."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from time import monotonic

import numpy as np
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from naugam_header_pair_cuts import groups,prune
from naugam_relative_cuts import domains,trie


def relations(rows,cuts):
    ds=domains(trie(rows),cuts,83,33,8,41)
    sets=np.array([[bool(mask & (1<<j)) for j in range(83)] for mask in ds])
    rules=list(groups(rows,cuts,list(combinations(range(83),2))))
    assert prune(sets,rules)
    return sets,rules


def formula(sets,rules):
    xs=[list(map(int,np.flatnonzero(v))) for v in sets]
    ids=[{p:1+c*83+p for p in ps} for c,ps in enumerate(xs)]
    cnf=[list(row.values()) for row in ids]
    top=83*83
    for vs in [*cnf.copy(),*[[row[p] for row in ids if p in row] for p in range(83)]]:
        if len(vs)>1:
            enc=CardEnc.atmost(vs,1,top_id=top)
            top=max(top,enc.nv)
            cnf.extend(enc.clauses)
    for (a,b),matrix in rules:
        for x in xs[a]:
            yes=[ids[b][y] for y in xs[b] if matrix[x,y]]
            if len(yes)<len(xs[b]):
                cnf.append([-ids[a][x],*yes])
    return cnf,ids


def attempts(initial,rows,cuts):
    violations=[]
    for panel,(row,cut) in enumerate(zip(rows,cuts)):
        pos=initial.copy()
        slots=[0]*83
        for c,x in enumerate(pos):
            slots[x]=c
        used=set()
        for t,c in enumerate(row):
            used.add(c)
            x=pos[c]
            if (x+t*8+cut)%83>=41:
                violations.append((panel,t,tuple(sorted(used))))
                break
            y=(x+33)%83
            b=slots[y]
            slots[x],slots[y]=b,c
            pos[c],pos[b]=y,x
    return violations


if __name__=='__main__':
    source=Path(__file__).resolve().parents[1]/'data/corpus.json'
    full=json.loads(source.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    headers=[r[0] for r in full.values()]
    cuts=[25*(h-headers[0])%83 for h in headers]
    sets,rules=relations(rows,cuts)
    cnf,ids=formula(sets,rules)
    blocks=set()
    status='capped'
    witness=None
    iterations=0
    first=None
    start=monotonic()
    with Cadical195(bootstrap_with=cnf) as sat:
        while iterations<10000 and monotonic()-start<90:
            sat.conf_budget(30000)
            ok=sat.solve_limited()
            if ok is None:
                break
            if not ok:
                status='UNSAT'
                break
            model=set(sat.get_model())
            positions=[next(p for p,v in row.items() if v in model) for row in ids]
            issues=attempts(positions,rows,cuts)
            if first is None:
                first=dict(positions=positions,first_failures=[(p,t+1) for p,t,_ in issues])
            if not issues:
                status='SAT'
                witness=positions
                break
            iterations+=1
            for _,_,used in issues:
                clause=tuple(-ids[c][positions[c]] for c in used)
                if clause not in blocks:
                    blocks.add(clause)
                    sat.add_clause(list(clause))
    print(status,iterations,len(blocks),round(monotonic()-start,1),flush=True)
    paths=(source,Path(__file__),Path(__file__).with_name('naugam_header_pair_cuts.py'),Path(__file__).with_name('naugam_relative_cuts.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(status=status,iterations=iterations,
        cuts=cuts,block_count=len(blocks),root_clauses=len(cnf),elapsed=monotonic()-start,first=first,witness=witness,
        coords='All raw[1,end), common unknown circle, header multiplier25, no plaintext ties. Only tracked root positions of prefix letters used in blocking clauses.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
