import itertools
import runpy
import time
from pathlib import Path

import numpy as np
from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent/"landing_skip_full_codec"
finish = runpy.run_path(str(PRIOR/"decompose.py"))
core = finish["core"]
decode = finish["check"]["decode"]
P = 83


def complete(data,case,ties,windows,which,selected,deadline):
    words,pairs,labels,available,ids = case
    active = sorted(set(labels)|{17,36})
    cols = {x:i for i,x in enumerate(active)}
    y = core["OLD"]["coefficients"](pairs,labels,available,ids,selected)
    a = np.zeros((len(y)+2,len(active)+1),dtype=np.int64)
    a[:len(y),[cols[x] for x in labels]] = y
    a[-2,cols[17]] = 1
    a[-1,cols[36]] = a[-1,-1] = 1
    form,_,pivot = core["reduce"](a)
    if len(active) in pivot:
        return dict(status="ANCHORS_INCONSISTENT")
    free = sorted(set(range(len(active)))-set(pivot))
    if len(free)>2:
        return dict(status="TOO_MANY_FREE",free=len(free))
    tied = {w:ids.get(w) in selected for group in pairs for w in group}
    within = sorted({w for w in words.values() if all(x in cols for x in w)})
    remaining = sorted(set(words.values())-set(within))
    fixed = [[-u-1,-(2*u%P)-1] for u in range(1,P)]+[[1]]
    scope = [list(zip(data[p][j:k],data[q][l:m],strict=True))
             for w in windows for (p,j,k),(q,l,m) in [w["cells"]]]
    counts = dict(placements=0,distinct=0,branch_compatible=0,
                  compatible_books=0,rank_nodes=0)
    status = "EXHAUSTED"
    try:
        for values in itertools.product(range(P),repeat=len(free)):
            if time.monotonic()>=deadline:
                raise TimeoutError
            counts["placements"] += 1
            q = [-1]*P
            ranks = np.zeros(len(active),dtype=np.int64)
            ranks[free] = values
            ranks[pivot] = (form[:len(pivot),-1]-form[:len(pivot),free]@ranks[free])%P
            if len(set(ranks))!=len(ranks):
                continue
            counts["distinct"] += 1
            for label,v in zip(active,ranks,strict=True):
                q[label] = int(v)
            flags = [len({(q[b]-q[a])%P for a,b in pair})==1 for pair in scope]
            if flags!=[j==which for j in range(3)]:
                continue
            counts["branch_compatible"] += 1
            options = set()
            for w in within:
                a,b,c = (q[i] for i in w)
                u,v = (c-a)%P,(b-a)%P
                if w in tied:
                    options.add((v if tied[w] else u,))
                elif (c-b)%P==v:
                    options.add(tuple(sorted((u,v))))
                else:
                    options.add((u,))
            forced = {o[0] for o in options if len(o)==1}
            if any(2*u%P in forced for u in forced if u):
                continue
            with Solver(name="g4",bootstrap_with=fixed+[[u+1 for u in o] for o in sorted(options)]) as sat:
                for _ in range(64):
                    if not sat.solve():
                        break
                    counts["compatible_books"] += 1
                    assignment = sat.get_model()
                    book = {i-1 for i in assignment if i>0}
                    recovered = finish["fill"](q[:],remaining,book,counts,deadline)
                    if recovered:
                        ring = sorted(range(P),key=recovered.__getitem__)
                        inputs,modes = decode(data,ties,ring,book)
                        assert all(modes[w]==v for w,v in tied.items())
                        return dict(status="REPLAY",counts=counts,free=len(free),
                            ring=ring,book=sorted(book),translated=which,
                            used=len(set(inputs.values())),
                            code_hash=finish["check"]["sha"](bytes(inputs.values())))
                    sat.add_clause([-v for v in assignment])
                else:
                    status = "INCOMPLETE_BOOK_CAP"
    except TimeoutError:
        status = "INCOMPLETE_TIME"
    return dict(status=status,counts=counts,free=len(free))
