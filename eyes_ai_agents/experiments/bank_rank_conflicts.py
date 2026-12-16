"""Two independent clocks. Common initial states, one chosen by the emitted bank."""
import hashlib
import itertools
import json
import random
from collections import defaultdict, Counter
from pathlib import Path
from ortools.sat.python import cp_model
from repeat_supported_squares import edge,wins,rows,src,prior
here=Path(__file__).parent
def conflicts(ds,cutoff):
    seen=defaultdict(list)
    for p,r in ds.items():
        counts=Counter()
        for t,c in enumerate(r[1:cutoff+1],1):
            seen[c].append((p,t,counts.copy()));counts[c]+=1
    result={}
    for c,ls in seen.items():
        for (p,t,A),(q,s,B) in itertools.combinations(ls,2):
            keys=set(A)|set(B)
            diff=tuple(sorted((k,A[k]-B[k]) for k in keys if A[k]!=B[k]))
            if diff and diff[0][1]<0:diff=tuple((k,-v) for k,v in diff)
            if diff:result.setdefault((c,diff),(p,t,q,s))
    return result
def solve(ds,cutoff,policy,cap,known=None,restrict=None):
    con=conflicts(ds,cutoff);m=cp_model.CpModel()
    cards=sorted(set(x for row in ds.values() for x in row[1:]))
    bit={c:m.new_bool_var("") for c in cards}
    m.add(bit[cards[0]]==0);m.add(sum(bit.values())>=1)
    if known is not None:
        for c in cards:m.add(bit[c]==int(known[c]!=known[cards[0]]))
    if policy:
        for i,(p,t,q,s,n) in enumerate(wins):
            w=ds[p][t:t+n]
            for j,c in enumerate(w):
                if w.count(c)>1 or (i,j)==(1,28):m.add(bit[c]==bit[ds[q][s+j]])
        if policy=="separate":
            # Any fit on two rings needs the three N1698 blocks to span both.
            m.add(sum(bit[c] for c in (10,19,26))>=1)
            m.add(sum(bit[c] for c in (10,19,26))<=2)
    for idx,((c,diff),event) in enumerate(con.items()):
        if restrict is not None and (c,diff) not in restrict:continue
        small=sum(v*bit[k] for k,v in diff);total=sum(v for _,v in diff)
        for h in (-1,1):
            m.add(small!=h).only_enforce_if(bit[c])
            m.add(small!=total-h).only_enforce_if(bit[c].Not())
    sol=cp_model.CpSolver();sol.parameters.num_search_workers=8;sol.parameters.max_time_in_seconds=cap
    z=sol.solve(m)
    out=dict(n=cutoff,status=sol.status_name(z),branches=sol.num_branches,wall=sol.wall_time,pairs=len(con))
    if z in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        b1={c for c in cards if sol.value(bit[c])}
        for bank in (b1,set(cards)-b1):
            proj=[[c for c in r[1:cutoff+1] if c in bank] for r in ds.values()]
            for a,b in itertools.product(proj,repeat=2):
                assert all(x!=y for x,y in zip(a,b[1:]))
        out["bank1"]=sorted(b1)
    return out

def plant(seed):
    rng=random.Random(seed);deck=rng.sample(range(83),83)
    banks=[deck[:41],deck[41:]];known={c:j for j,b in enumerate(banks) for c in b}
    ds={}
    for p,r in rows.items():
        z=[0,0];ct=[-1]
        for _ in r[1:]:
            b=rng.randrange(2);h=2*rng.randrange((len(banks[b])-1)//2)
            ct.append(banks[b][(z[b]+h)%len(banks[b])]);z[b]+=1
        ds[p]=ct
    return ds,known,hashlib.sha256(bytes(deck)).hexdigest()

if __name__=="__main__":
    results=[];controls=[]
    for seed in range(16990,16994):
        ds,k,h=plant(seed);r=solve(ds,117,None,10,k)
        assert "bank1" in r;controls.append(h)
    for policy in (None,"separate"):
        for n in (25,40,60,137):
            r=solve(rows,n,policy,25);results.append(dict(policy=policy,**r));print(policy,n,r["status"],r["branches"],flush=True)
            if r["status"]=="INFEASIBLE":break
    path=Path(__file__)
    path.with_suffix(".json").write_text(json.dumps(dict(records=results,controls=controls,scope="All nine common body starts raw1, fixed move inside emitted ring, idle others, distinct heads and universal no doubles. First n body cells per panel if available, 137 covers all. Exact rank difference one only; not a full deck solver.",hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,src,prior,here/"repeat_supported_squares.py")})))
