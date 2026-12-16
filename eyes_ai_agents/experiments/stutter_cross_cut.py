"""Common-cut consequences if the 22 aligned W1/E2 reads are identical."""
from collections import defaultdict,Counter
from pathlib import Path
import hashlib,json,random
from stutter_weak_phase import data,old,src,prior,N,rot,ALL,mask

def components(edges):
    adj=defaultdict(list)
    for u,v,g in edges:
        adj[u].append((v,g));adj[v].append((u,-g))
    seen=set();groups=[]
    for c in range(N):
        if c in seen:continue
        rel={c:0};stack=[c]
        while stack:
            u=stack.pop()
            for v,s in adj[u]:
                x=(rel[u]+s)%N
                if v not in rel:rel[v]=x;stack.append(v)
                elif rel[v]!=x:return
        if len(set(rel.values()))!=len(rel):return
        groups.append(rel);seen.update(rel)
    return groups

def valid(groups,obs,d):
    pinned=[]
    for rel in groups:
        reads={( (v-z)%N,hit) for c,v in rel.items() for z,hit in obs[c]}
        occ=mask(rel.values());hd=mask(v for v,_ in reads);dest=mask((v-1-d*h)%N for v,h in reads)
        if hd&dest:return False
        dom=ALL
        for v,h in reads:
            one=1<<((-v)%N)
            dom&=one if h else ALL^one
        for v in range(N):
            if hd>>v&1:dom&=ALL^(1<<((-1-d-v)%N))
            if dest>>v&1:dom&=ALL^(1<<((-v)%N))
        if not dom:return False
        if dom.bit_count()==1:
            x=dom.bit_length()-1;pinned.append((rot(occ,x),rot(hd,x),rot(dest,x)))
    S=H=F=0
    for s,h,f in pinned:
        if s&S or h&F or f&H:return False
        S|=s;H|=h;F|=f
    return True

def run(rows,raw,d,idx,width=22,tie=True,first=False,selected=None):
    # First 24 inputs agree by synchronized roots and identical outputs.
    assert rows["E2"][1:25]==rows["E1"][1:25]
    w=rows["W1"];e=rows["E2"]
    phase=lambda t:t-1+d*(t>raw)
    ties=[(w[34+k],w[64+k],phase(64+k)-phase(34+k)) for k in idx]
    fixedobs=defaultdict(list)
    for p in ("E1","W1"):
        for t,c in enumerate(rows[p][1:],1):
            fixedobs[c].append(((t-1+d*(p=="W1" and t>raw))%N,p=="W1" and t==raw))
    records=[]
    for count in range(11):
        extra=[(w[30+k],e[35+k],5+d*count) for k in (range(width) if selected is None else selected)] if tie else []
        groups=components(ties+extra)
        if not groups:continue
        tests=[]
        for bits in range(1024):
            if bits.bit_count()!=count:continue
            obs=defaultdict(list,{c:ls.copy() for c,ls in fixedobs.items()})
            z=24
            for t in range(25,35+width):
                hit=bool(t<35 and bits>>(t-25)&1)
                obs[e[t]].append((z,hit))
                z=(z+1+d*hit)%N
            if valid(groups,obs,d):
                tests.append(bits)
                if first:return [dict(count=count,passing=tests)]
        records.append(dict(count=count,passing=tests))
    return records

if __name__=="__main__":
    idx=old["repeat_positions"]["indices"];results=[];ctrl=[]
    for case in old["joint"]:
        # Construct E2 by copying E1's first 24 heads, then ten chosen heads,
        # then W1's known aligned heads. The true cut pattern must survive.
        v=case["result"];root=v["root"];rng=random.Random(case["raw"])
        gap=[rng.choice(v["heads"]) for _ in range(10)];gap[3]=0
        word=v["words"][0][:24]+gap+v["words"][1][29:51]
        z=0;c=[]
        for h in word:c.append(root[(z+h)%83]);z=(z+1+55*(h==0))%83
        bits=sum(1<<j for j,h in enumerate(gap) if h==0)
        records=run({**data,"E2":[-1]+c},case["raw"],55,idx)
        assert any(bits in r["passing"] for r in records)
        ctrl.append(dict(raw=case["raw"],bits=bits))
    for _,p,t,d in old["repeat_positions"]["survivors"]:
        records=run(data,t+1,d,idx)
        results.append(dict(raw=t+1,delta=d,counts=records))
    print("graph",sum(bool(r["counts"]) for r in results),"phase survivors",[(r["raw"],r["delta"],sum(len(x["passing"]) for x in r["counts"])) for r in results if any(x["passing"] for x in r["counts"])])
    # Contrast input equality with merely using the ordinary cut.
    def candidates(width,tie):
        return [(t+1,d) for _,_,t,d in old["repeat_positions"]["survivors"]
                if any(r["passing"] for r in run(data,t+1,d,idx,width,tie,True))]
    class_only=candidates(22,False)
    lo,hi=0,22
    while hi-lo>1:
        mid=(lo+hi)//2
        if candidates(mid,True):lo=mid
        else:hi=mid
    boundary=dict(last_open_width=lo,first_empty_width=hi,last_candidates=candidates(lo,True),
                  class_only_at_22=class_only)
    print("equal-prefix screen boundary",lo,hi,"class-only schedules",len(class_only),flush=True)
    # Tying both ends of a repeated CT pair forces equal phase difference at
    # those endpoints. W1 is all ordinary; the E2 trigger count in a span <83
    # must therefore be zero (d != 0 mod the prime 83).
    sparse=[]
    offsets=[k for k,c in enumerate(data["W1"][30:52]) if data["W1"][30:52].count(c)>1]
    for selected in ([0,8],[0,4,8,21],offsets):
        width=max(selected)+1;covered=set()
        for i in selected:
            covered.add(i) # tied to an ordinary W1 input
            for j in selected:
                if i<j and data["W1"][30+i]==data["W1"][30+j]:
                    assert data["E2"][35+i]==data["E2"][35+j]
                    covered.update(range(i,j))
        assert covered==set(range(width))
        alive=[(t+1,d) for _,_,t,d in old["repeat_positions"]["survivors"]
               if any(r["passing"] for r in run(data,t+1,d,idx,width,True,True,selected))]
        sparse.append(dict(indices=selected,survivors=alive))
        print("sparse",len(selected),len(alive),flush=True)
    files=(Path(__file__),Path(__file__).with_name("stutter_weak_phase.py"),src,prior)
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=results,controls=ctrl,boundary=boundary,sparse=sparse,scope="E1/W1 raw[1,end), W1 12 PT ties, additional W1 raw[30,52) = E2[35,57) PT. E2 all 1024 prior trigger placements per schedule. Exposed corpus.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
