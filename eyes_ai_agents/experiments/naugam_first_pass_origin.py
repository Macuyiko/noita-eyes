"""First passive hit by a named mover, including after any number of active reads."""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from naugam_root_neighbors import control

N,D,S,K=83,33,8,41
ALL=(1<<N)-1
WINDOW=(1<<K)-1
def rot(x,k):
    k%=N
    return ((x<<k)|(x>>(N-k)))&ALL
PART=rot(WINDOW,D)
def back(mask, active):
    if active:return rot(mask,-S-D)&WINDOW
    return rot(mask,-S)|(rot(mask,D-S)&PART)

def members(mask):
    while mask:
        bit=mask&-mask
        yield bit.bit_length()-1
        mask^=bit

def vid(c,x):return 1+N*c+x

def model(rows,known=None,metadata=None):
    domains=[ALL]*N
    suffixes=[]
    for row in rows:
        tails=[]
        for c in range(N):
            tail=[ALL]*(len(row)+1)
            for u in range(len(row)-1,-1,-1):tail[u]=back(tail[u+1],row[u]==c)
            domains[c]&=tail[0]
            tails.append(tail)
        suffixes.append(tails)
    cnf=[];clauses=[];top=N*N
    for c,domain in enumerate(domains):
        cnf.extend([[-vid(c,x)] for x in members(ALL^domain)])
    for perm in (False,True):
        for i in range(N):
            vs=[vid(j,i) if perm else vid(i,j) for j in range(N)]
            cnf.append(vs)
            enc=CardEnc.atmost(vs,1,top_id=top)
            cnf.extend(enc.clauses);top=enc.nv
    for panel,(row,tails) in enumerate(zip(rows,suffixes)):
        @lru_cache(None)
        def origins(u,h):
            a=row[u]
            if not (tails[a][u]>>h)&1:return 0
            mask=1<<h
            for t in range(u-1,-1,-1):mask=back(mask,row[t]==a)
            return mask&domains[a]
        for c in set(row):
            for x in members(domains[c]):
                p=x;opts={};unit=False
                for u,a in enumerate(row):
                    # Before the first passive hit the card follows deterministic active moves.
                    if a==c:
                        if p>=K:break
                        p=(p+D+S)%N
                    else:
                        h=(p-D)%N
                        after=(h+S)%N
                        if h<K and (tails[c][u+1]>>after)&1:
                            m=origins(u,h)&~(1<<x)
                            if m:
                                opts[a]=opts.get(a,0)|m
                                if opts[a]==domains[a]&~(1<<x):
                                    unit=True;break
                        p=(p+S)%N
                else:continue  # no passive hit needed on this row
                if unit:continue
                literals=[vid(a,y) for a,m in opts.items() for y in members(m)]
                clauses.append([-vid(c,x),*literals])
                if metadata is not None:metadata.append((panel,u+1,c,x,len(set(row[:u+1]))<u+1))
        origins.cache_clear()
    if known is not None:
        chosen={vid(c,x) for x,c in enumerate(known)}
        assert all(any((v in chosen) if v>0 else (-v not in chosen) for v in cl) for cl in clauses)
        assert all(domains[c]>>x&1 for x,c in enumerate(known))
    return cnf,clauses

def run():
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'naugam_joint_pair_witness.json',here/'naugam_predecessor_witness.json',Path(__file__),here/'naugam_root_neighbors.py']
    rows=[r[1:] for r in json.loads(files[0].read_bytes())['full'].values()]
    plants,known=control(rows,D,S,K)
    _,test=model(plants,known)
    metadata=[]
    base,rules=model(rows,metadata=metadata)
    old=json.loads(files[1].read_bytes())['physical_deck']
    chosen={vid(c,x) for x,c in enumerate(old)}
    failures=[cl for cl in rules if -cl[0] in chosen and not chosen.intersection(cl[1:])]
    print('clauses',len(rules),'old fail',len(failures),flush=True)
    results={}
    with Cadical195(bootstrap_with=base+rules) as solver:
        for alt in (None,49,54,75):
            assumptions=[] if alt is None else [vid(60,18),vid(alt,68)]
            solver.conf_budget(30000)
            ok=solver.solve_limited(assumptions=assumptions)
            key=None
            if ok:
                vs=set(solver.get_model())
                key=[next(c for c in range(N) if vid(c,x) in vs) for x in range(N)]
                assert all(any((v in vs) if v>0 else (-v not in vs) for v in cl) for cl in rules)
            results[str(alt)]={'feasible':ok,'deck':key}
            print(alt,ok,flush=True)
    late=[(m,cl) for m,cl in zip(metadata,rules) if m[-1] and -cl[0] in chosen and not chosen.intersection(cl[1:])]
    print('repeat-prefix violations',len(late),'smallest',min(late,key=lambda v:len(v[1])) if late else None,flush=True)
    result=dict(late_failed_count=len(late),late_example=min(late,key=lambda v:len(v[1])) if late else None,results=results,clause_count=len(rules),old_key_violations=len(failures),shortest_failed=min(failures,key=len) if failures else None,control_clauses=len(test),known_control_hash=sha256(bytes(known)).hexdigest(),coordinates="Common raw1 shared root, D33 right S8 K41, 1027 cells, all previous exposure. Each row/card has a separate existential first passive hit. 30000 SAT conflicts per assumption.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
if __name__=="__main__":run()

