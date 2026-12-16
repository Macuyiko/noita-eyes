"""Single special head and two cuts: necessary phase constraints and physical matching."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit
here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
rows=json.loads(src.read_bytes())["full"]
assert sum(map(len,rows.values()))==1036
a,b=[np.array(rows[p][1:]) for p in ("E1","W1")]

@njit
def prefix(a,b,p,t,delta):
    # For any ordinary emission at phase z, that label is unreadable at
    # phase z+1. Applies across panels as they use one common initial chart.
    seen=np.zeros((83,83),np.uint8)
    banned=np.zeros_like(seen)
    special=(a if p==0 else b)[t]
    trigger_slot=t%83 # initial slot of special label, head zero
    heads=np.zeros(83,np.uint8)
    for i in range(max(len(a),len(b))):
        for j in range(2):
            r=a if j==0 else b
            if i>=len(r):continue
            hit=j==p and t==i
            z=(i+delta*(j==p and i>t))%83
            c=r[i]
            step=1+delta if hit else 1
            if banned[c,z] or seen[c,(z+step)%83]:return i
            seen[c,z]=1;banned[c,(z+step)%83]=1
            if c==special:
                h=(trigger_slot-z)%83
                if (h==0)!=hit:return i
                heads[h]=1
                if heads[(-1-delta)%83] or heads[1]:return i
                if h and heads[(h-1)%83]:return i
                if h!=82 and heads[(h+1)%83]:return i
    return max(len(a),len(b))

def grid(a,b):
    ans=[]
    for p,r in enumerate((a,b)):
        for t in range(len(r)):
            for d in range(1,83):
                n=prefix(a,b,p,t,d)
                if n>t:ans.append((n,p,t,d))
    return ans

rng=np.random.default_rng(1691)
plants=[]
for _ in range(32):
    h=np.array([0,2,4,8,16,32]);d=int(rng.choice([z for z in range(1,83) if (-1-z)%83 not in h]))
    r=rng.permutation(83);p=int(rng.integers(2));t=int(rng.integers(98))
    out=[]
    for j,length in enumerate((98,102)):
        pos=0;ct=[]
        for i in range(length):
            head=0 if (p,t)==(j,i) else int(rng.choice(h[1:]))
            ct.append(r[(pos+head)%83]);pos+=1+(d if head==0 else 0)
        out.append(np.array(ct))
    assert prefix(*out,p,t,d)==102
    plants.append(hashlib.sha256(repr((p,t,d,r.tolist())).encode()).hexdigest())
res=grid(a,b)
best=max(x[0] for x in res)
winners=[x for x in res if x[0]==best]
print("upper",best,"ties",len(winners),"top",winners[:8])
out=dict(upper=best,winners=winners,plants=plants,scope="E1/W1 bodies raw[1,end), common initial deck, ordinary left1, exactly one read of special head0 cut 1+delta, universal no doubles. Prefix length at first conflict, previously exposed.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})
from scipy.optimize import linear_sum_assignment
from itertools import combinations
from private_clock_six_heads import maximal_masks

@njit
def allowed(h,a,b,p,t,d):
    opts=np.ones((83,83),np.uint8)
    for j in range(2):
        r=a if j==0 else b
        for i in range(len(r)):
            z=(i+d*(j==p and i>t))%83
            for x in range(83):
                if not h[(x-z)%83]:opts[r[i],x]=0
    return opts

def physical(h,a,b,p,t,d):
    opts=allowed(h,a,b,p,t,d)
    if not opts.any(axis=1).all():return
    label=(a if p==0 else b)[t]
    tt=t%83
    for x in np.flatnonzero(opts[label]):
        special=(int(x)-tt)%83
        if h[(special-1-d)%83]:continue
        ok=opts.copy()
        ok[label,:]=0;ok[label,x]=1
        for j,r in enumerate((a,b)):
            for i,c in enumerate(r):
                if (j,i)!=(p,t):
                    z=i+d*(j==p and i>t)
                    ok[c,(special+z)%83]=0
        if not ok.any(axis=1).all():continue
        cards,slots=linear_sum_assignment(1-ok)
        if not ok[cards,slots].all():continue
        root=np.empty(83,dtype=int);root[slots]=cards
        inputs=[];hits=[]
        for j,r in enumerate((a,b)):
            deck=root.copy();word=[]
            for i,c in enumerate(r):
                v=int(np.flatnonzero(deck==c)[0]);assert h[v]
                word.append(v)
                if v==special:hits.append((j,i))
                deck=np.roll(deck,-(1+d*(v==special)))
            inputs.append(word)
        assert hits==[(p,t)]
        heads=sorted(set(inputs[0]+inputs[1]))
        assert all((v-1-d*(v==special))%83 not in heads for v in heads)
        return dict(root=root.tolist(),inputs=inputs,heads=heads,special=special,delta=d,panel=p,raw=t+1)

# Prefer a latest possible fork; failures on these maximal layouts alone are not exclusions.
winners.sort(key=lambda w:-w[2])
found=None;attempts=0
for k in (41,40,39):
    for h in maximal_masks(k):
        for _,p,t,d in winners:
            attempts+=1
            found=physical(h,a,b,p,t,d)
            if found:break
        if found:break
    if found:break
assert found
found["key_hash"]=hashlib.sha256(json.dumps(found,sort_keys=True).encode()).hexdigest()
out.update(physical=found,attempts=attempts)
print("physical",found["panel"],found["raw"],found["delta"],len(found["heads"]),attempts,flush=True)
def tie_filter(p,t,d,indices,options=None):
    # Origins and heads normalized by setting the trigger head to zero.
    from collections import defaultdict
    adj=defaultdict(list);obs=defaultdict(list)
    for j,r in enumerate((a,b)):
        for i,c in enumerate(r):
            phase=(i+d*(j==p and i>t))%83
            obs[int(c)].append((phase,(j,i)==(p,t)))
    for k in indices:
        i=33+k;j=63+k
        gap=(j-i+d*((p==1 and j>t)-(p==1 and i>t)))%83
        u,v=int(b[i]),int(b[j])
        adj[u].append((v,gap));adj[v].append((u,-gap))
    done=set()
    for c in obs:
        if c in done:continue
        rel={c:0};stack=[c]
        while stack:
            u=stack.pop()
            for v,gap in adj[u]:
                x=(rel[u]+gap)%83
                if v not in rel:rel[v]=x;stack.append(v)
                elif rel[v]!=x:return False
        done.update(rel)
        if len(set(rel.values()))!=len(rel):return False
        reads={( (r-phase)%83,hit) for u,r in rel.items() for phase,hit in obs[u]}
        # A component has one free translation; internal guarded moves
        # and a read/destination collision with the global trigger head matter.
        dest={(v-1-d*hit)%83 for v,hit in reads}
        if dest & {v for v,_ in reads}:return False
        shifts=[x for x in range(83) if all(((v+x)%83==0)==hit and (v+x)%83!=(-1-d)%83
                       for v,hit in reads) and (-x)%83 not in dest]
        if not shifts:return False
        if options is not None:options.append((rel,reads,dest,shifts))
    return True

from collections import Counter
counts=Counter(b[33:59].tolist())
repeat=[k for k in range(26) if counts[b[33+k]]>1]
true=[k for k in range(26) if found["inputs"][1][33+k]==found["inputs"][1][63+k]]
assert tie_filter(found["panel"],found["raw"]-1,found["delta"],true)
for name,indices in [("repeat_positions",repeat),("all26",list(range(26)))]:
    fitting=[w for w in winners if tie_filter(*w[1:],indices)]
    out[name]=dict(indices=indices,survivors=fitting)
    print(name,len(indices),len(fitting))
def joint(p,t,d,indices):
    from ortools.sat.python import cp_model
    model=cp_model.CpModel()
    heads=[model.new_bool_var(f"h{i}") for i in range(83)]
    owners=[[] for _ in range(83)]
    opts=[];choices=[]
    assert tie_filter(p,t,d,indices,opts)
    for rel,reads,dest,shifts in opts:
        picks=[]
        for x in shifts:
            use=model.new_bool_var("use");picks.append(use)
            for v in rel.values():owners[(v+x)%83].append(use)
            for v,hit in reads:model.add_implication(use,heads[(v+x)%83])
            for v in dest:model.add_implication(use,heads[(v+x)%83].Not())
        model.add_exactly_one(picks);choices.append(picks)
    for group in owners:model.add_at_most_one(group)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=8
    solver.parameters.max_time_in_seconds=45
    status=solver.solve(model)
    result=dict(status=solver.status_name(status),branches=solver.num_branches,wall=solver.wall_time)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        root=[None]*83
        for (rel,_,_,shifts),picks in zip(opts,choices):
            x=next(v for v,f in zip(shifts,picks) if solver.value(f))
            for c,v in rel.items():root[(x+v)%83]=c
        unused=iter(sorted(set(range(83))-set(root)))
        root=[next(unused) if c is None else c for c in root]
        words=[];hits=[]
        for j,r in enumerate((a,b)):
            deck=np.array(root);word=[]
            for i,c in enumerate(r):
                h=int(np.flatnonzero(deck==c)[0]);word.append(h)
                if h==0:hits.append((j,i))
                deck=np.roll(deck,-1-d*(h==0))
            words.append(word)
        H=set(words[0]+words[1])
        assert hits==[(p,t)] and all((v-1-d*(v==0))%83 not in H for v in H)
        assert all(words[1][33+k]==words[1][63+k] for k in indices)
        result.update(root=root,words=words,heads=sorted(H))
    return result

out["joint"]=[]
for _,p,t,d in out["all26"]["survivors"]:
    result=joint(p,t,d,list(range(26)))
    out["joint"].append(dict(panel=p,raw=t+1,delta=d,result=result))
    print("joint",p,t+1,d,result["status"],flush=True)
for item in out["joint"]:
    v=item["result"]
    if "root" not in v:continue
    v["key_hash"]=hashlib.sha256(json.dumps([v["root"],v["heads"],item["delta"]]).encode()).hexdigest()
    for name in ("E2",):
        deck=np.array(v["root"]);H=set(v["heads"])
        for raw,c in enumerate(rows[name][1:],1):
            h=int(np.flatnonzero(deck==c)[0])
            if h not in H:break
            deck=np.roll(deck,-1-item["delta"]*(h==0))
        else:raw=None
        v["first_invalid_"+name]=raw
        print(name,item["raw"],raw)
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
