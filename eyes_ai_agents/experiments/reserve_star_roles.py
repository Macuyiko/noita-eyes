"""H1's two full stars must share a relative four-cycle in initial role coordinates."""
from itertools import combinations, permutations
from pathlib import Path
import hashlib
import json
import random
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical195

ROOT=Path(__file__).resolve().parents[1]


def paths(a,b):
    f=dict(zip(a,b))
    assert len(set(f.values()))==len(f) and all(f[x]==y for x,y in zip(a,b))
    seen=set()
    groups=[]
    for first in [*sorted(set(f)-set(f.values())),*f]:
        if first in seen:
            continue
        g=[]
        c=first
        while c not in seen:
            seen.add(c)
            g.append(c)
            if c not in f:
                break
            c=f[c]
        groups.append(g)
    return groups


def screen(rows,a,b,n,q):
    groups=sorted(paths(a,b),key=lambda g:(-len(g),g))
    first=groups[0]
    second=groups[1] if len(groups)>1 and len(groups[1])==4 else []
    assert len(first)==4
    v=lambda c,j:1+4*c+j
    constraints=[]
    for c in range(n):
        for j,k in combinations(range(4),2):
            constraints.append([-v(c,j),-v(c,k)])
    for row in rows:
        for x,y in zip(row,row[1:]):
            for j in range(4):
                constraints.append([-v(x,j),-v(y,j)])
    for x,y in set(zip(a,b)):
        for j in range(4):
            u,w=v(x,j),v(y,(j+1)%4)
            constraints.extend([[-u,w],[-w,u]])
    top=4*n
    for j in range(4):
        enc=CardEnc.atleast([v(c,j) for c in range(n)],q,top_id=top,encoding=EncType.totalizer)
        constraints.extend(enc.clauses)
        top=enc.nv
    out={}
    for shift in range(4 if second else 1):
        pins=[v(x,j) for j,x in enumerate(first)]+[v(x,(j+shift)%4) for j,x in enumerate(second)]
        with Cadical195(bootstrap_with=constraints) as solver:
            solver.conf_budget(100000)
            sat=solver.solve_limited(assumptions=pins)
            out[shift]=dict(status={True:'possible',False:'no',None:'cap'}[sat])
            if sat:
                selected=set(solver.get_model())
                role={c:j for c in range(n) for j in range(4) if v(c,j) in selected}
                assert all(sum(vv==j for vv in role.values())>=q for j in range(4))
                assert all(x not in role or y not in role or role[x]!=role[y] for row in rows for x,y in zip(row,row[1:]))
                assert all((x in role)==(y in role) and (x not in role or role[y]==(role[x]+1)%4) for x,y in zip(a,b))
                out[shift]['role']=role
    return out


def one_break(rows,a,b,cut,q,n=83):
    blocks=[{c} for c in range(n)]
    for i,(x,y) in enumerate(zip(a,b)):
        if i!=cut:
            joined=blocks[x]|blocks[y]
            for z in joined:
                blocks[z]=joined
    groups=sorted(set(tuple(sorted(g)) for g in blocks))
    full=next((g for g in groups if len(g)==4),())
    # The offsets differ by 35. Each update on a full star is one transposition.
    odd=[p for p in permutations(range(4)) if sum(p[i]>p[j] for i,j in combinations(range(4),2))%2]
    v=lambda c,j:1+4*c+j
    select=lambda side,i:4*n+1+side*len(odd)+i
    clauses=[]
    for c in range(n):
        clauses.extend([[-v(c,i),-v(c,j)] for i,j in combinations(range(4),2)])
    for edges in (zip(row,row[1:]) for row in rows):
        for x,y in edges:
            clauses.extend([[-v(x,j),-v(y,j)] for j in range(4)])
    for g in groups:
        for x,y in combinations(g,2):
            clauses.extend([[-v(x,j),-v(y,j)] for j in range(4)])
        if len(g)==4:
            clauses.extend([[v(x,j) for j in range(4)] for x in g])
    clauses.extend([[v(c,i)] for i,c in enumerate(full)])
    for side,edges in enumerate((set(zip(a[:cut],b[:cut])),set(zip(a[cut+1:],b[cut+1:])))):
        clauses.append([select(side,i) for i in range(len(odd))])
        for i,p in enumerate(odd):
            flag=select(side,i)
            for x,y in edges:
                for j in range(4):
                    u,w=v(x,j),v(y,p[j])
                    clauses.extend([[-flag,-u,w],[-flag,-w,u]])
    for i,p in enumerate(odd):
        for j,r in enumerate(odd):
            if sum(x!=y for x,y in zip(p,r)) not in (0,3):
                clauses.append([-select(0,i),-select(1,j)])
    top=select(1,len(odd)-1)
    for j in range(4):
        enc=CardEnc.atleast([v(c,j) for c in range(n)],q,top_id=top,encoding=EncType.totalizer)
        clauses.extend(enc.clauses)
        top=enc.nv
    with Cadical195(bootstrap_with=clauses) as solver:
        solver.conf_budget(100000)
        answer=solver.solve_limited()
        return {True:'possible',False:'no',None:'cap'}[answer]


if __name__=='__main__':
    corpus=ROOT/'data/corpus.json'
    panels=json.loads(corpus.read_text())['full']
    # Two identical full stars plus a third full star. Generate a three-step
    # shift of the entry chart then a common word on both charts.
    stars=[[4*s+i for i in range(4)] for s in range(3)]
    def emit(state,s,j):
        c=state[s][j]
        for group in state:
            group[0],group[j]=group[j],group[0]
        return c
    left=[s.copy() for s in stars]
    right=[s.copy() for s in stars]
    for j in (1,2,3):
        emit(right,2,j)
    a=[]
    b=[]
    for s in (0,1):
        for c in stars[s][:3]:
            if left[s].index(c)==0:
                j=next(j for j in range(1,4) if left[s][j]!=c)
                emit(left,2,j)
                emit(right,2,j)
            j=left[s].index(c)
            a.append(emit(left,s,j))
            b.append(emit(right,s,j))
    plant=screen([],a,b,12,3)
    assert any(v['status']=='possible' for v in plant.values())
    rng=random.Random(1396)
    for trial in range(15):
        first=[(rng.randrange(3),rng.randint(1,3)) for _ in range(31)]
        second=first.copy()
        cut=rng.randrange(31)
        g,j=second[cut]
        second[cut]=(g,j%3+1)
        state=[s.copy() for s in stars]
        trace=[emit(state,s,j) for s,j in first+[(rng.randrange(3),rng.randint(1,3)) for _ in range(4)]+second]
        assert one_break([trace],trace[:31],trace[35:],cut,3,12)=='possible'
    a=panels['E2'][40:71]
    b=panels['E2'][75:106]
    results={start:screen([r[start:] for r in panels.values()],a,b,83,14) for start in (0,1)}
    print({s:[v['status'] for v in r.values()] for s,r in results.items()})
    rows=[r[1:] for r in panels.values()]
    omissions={}
    for i in range(len(a)):
        omissions[40+i]=one_break(rows,a,b,i,14)
    passing=[t for t,status in omissions.items() if status=='possible']
    print('single omissions passing',passing,'caps',list(omissions.values()).count('cap'),flush=True)
    widths={}
    for q in range(13,1,-1):
        outcomes=screen(rows,a,b,83,q)
        widths[q]={s:v['status'] for s,v in outcomes.items()}
        if 'possible' in widths[q].values():
            break
    print('full-star counts',widths)
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,raw1_omissions=omissions,
        raw1_counts=widths,
        coordinates='raw zero-based header-inclusive; H1 E2[40:71) E2[75:106); whole panels from raw0/1',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__))})))
