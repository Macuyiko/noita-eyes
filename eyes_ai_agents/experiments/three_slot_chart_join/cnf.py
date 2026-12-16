"""Small unknown-chart deck CNF for one candidate component."""
import itertools,json,sys
from pathlib import Path
from pysat.formula import CNF,IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver

def encode(seq,k):
    ids=IDPool();f=CNF()
    def new():return ids.id()
    def one(v):
        f.append(v)
        for a,b in itertools.combinations(v,2):f.append([-a,-b])
    def equal(conds,a,b):
        f.append([-v for v in conds]+[-a,b])
        f.append([-v for v in conds]+[a,-b])
    def conj(a,b):
        v=new();f.extend([[-v,a],[-v,b],[-a,-b,v]]);return v
    slots=2*k+1
    labels=sorted({c for _,c in seq})
    ranks={c:i for i,c in enumerate(labels)}
    assert len(labels)<=slots
    bits=(slots-1).bit_length()
    attach=[[new() for _ in range(2*u+1)] for u in range(k)]
    for row in attach:one(row)
    selects={t:[new() for _ in range(k)] for t,_ in seq}
    for row in selects.values():one(row)
    def state():return [[new() for _ in range(bits)] for q in range(slots)]
    d=state()
    # Exactly one slot for each observed card. Other labels may share a dummy bit pattern.
    for c in range(len(labels)):
        matches=[]
        for row in d:
            m=new();matches.append(m)
            pattern=[v if c>>b&1 else -v for b,v in enumerate(row)]
            for lit in pattern:f.append([-m,lit])
            f.append([m]+[-lit for lit in pattern])
        one(matches)
    for token,c in seq:
        active=selects[token]; rank=ranks[c];dest=state()
        terms=[[conj(active[u],v) for v in attach[u]] for u in range(k)]
        isz=[new() for _ in range(slots)]
        for q,z in enumerate(isz):
            choices=[row[q] for row in terms if q<len(row)]
            for v in choices:f.append([-v,z])
            f.append([-z]+choices)
        oldz=[new() for _ in range(bits)];oldt=[new() for _ in range(bits)]
        for q,z in enumerate(isz):
            used=[z]
            if q:used.append(active[(q-1)//2])
            for b in range(bits):
                equal([z],d[q][b],oldz[b])
                equal([z],dest[q][b],oldt[b])
                equal([-v for v in used],dest[q][b],d[q][b])
        for u,v in enumerate(active):
            h,t=2*u+1,2*u+2
            for b in range(bits):
                f.append([-v,d[h][b] if rank>>b&1 else -d[h][b]])
                equal([v],d[t][b],oldt[b])
                equal([v],dest[t][b],d[h][b])
                equal([v],dest[h][b],oldz[b])
        d=dest
    return f,attach,selects

def job(task):
    idx,seq,k,conf=task
    f,att,sel=encode(seq,k)
    with Solver(name='cadical195',bootstrap_with=f.clauses) as s:
        s.conf_budget(conf);ok=s.solve_limited()
        rec=dict(idx=idx,k=k,status=str(ok),stats=s.accum_stats())
        if ok:
            pos={v for v in s.get_model() if v>0}
            get=lambda row:next(i for i,v in enumerate(row) if v in pos)
            rec.update(chart=list(map(get,att)),word=[get(sel[i]) for i,c in seq])
        return rec
