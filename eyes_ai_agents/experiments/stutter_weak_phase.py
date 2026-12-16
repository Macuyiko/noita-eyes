"""Prune phase paths by each linked set of card origins, without guessing E2 plaintext."""
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path
N=83
ALL=(1<<N)-1
here=Path(__file__).resolve().parent
src=here.parent/"data/corpus.json"
prior=here/"stutter_single_cut.json"
data=json.loads(src.read_bytes())["full"]
assert sum(map(len,data.values()))==1036
old=json.loads(prior.read_bytes())
def rot(m,k):
    k%=N
    return ((m<<k)&ALL)|(m>>(N-k))
def mask(vals):
    return sum(1<<int(x) for x in set(vals))
def parts(raw,d,indices,stream):
    obs=defaultdict(list);adj=defaultdict(list)
    for name in ("E1","W1"):
        for t,c in enumerate(data[name][1:],1):
            obs[c].append(((t-1+d*(name=="W1" and t>raw))%N,name=="W1" and t==raw))
    for k in indices:
        i,j=34+k,64+k
        u,v=data["W1"][i],data["W1"][j]
        gap=j-i+d*((j>raw)-(i>raw))
        adj[u].append((v,gap));adj[v].append((u,-gap))
    seen=set();groups=[]
    for c in sorted(set(obs)|set(stream)):
        if c in seen:continue
        rel={c:0};stack=[c]
        while stack:
            u=stack.pop()
            for v,step in adj[u]:
                off=(rel[u]+step)%N
                if v not in rel:rel[v]=off;stack.append(v)
                else:assert rel[v]==off
        seen.update(rel)
        choices=[]
        for x in range(N):
            pos={c:(v+x)%N for c,v in rel.items()}
            reads={((pos[c]-z)%N,hit) for c in pos for z,hit in obs[c]}
            if any((v==0)!=hit for v,hit in reads):continue
            heads={0}|{v for v,_ in reads}
            dest={(-1-d)%N}|{(v-1-d*h)%N for v,h in reads}
            if heads&dest:continue
            slots=mask(pos.values())
            ordheads=set(range(1,N))-dest-{(v+1)%N for v in heads}
            omask=mask((-v)%N for v in ordheads)
            allowed={c:(rot(omask,v),1<<v) for c,v in pos.items()}
            default=(ALL,ALL^slots)
            choices.append(([allowed.get(c,default) for c in stream],slots,mask(heads),mask(dest),x))
        groups.append(choices)
    return sorted(groups,key=len)

def path(a,b,local,d):
    f=1;left=[]
    for normal,hit,(u,v) in zip(a,b,local):
        p=f&normal&u;q=f&hit&v
        left.append((p,q));f=rot(p,1)|rot(q,1+d)
        if not f:return
    answer=[]
    for p,q in reversed(left):
        p&=rot(f,-1);q&=rot(f,-1-d)
        answer.append((p,q));f=p|q
    return reversed(answer)

def screen(raw,d,idx,stream,truth=None):
    gs=parts(raw,d,idx,stream)
    a=[ALL]*len(stream);b=a.copy()
    trace=[]
    for sweep in range(12):
        before=(sum(v.bit_count() for v in a+b),sum(map(len,gs)))
        for j,g in enumerate(gs):
            S=H=D=0
            for k,other in enumerate(gs):
                if k!=j and len(other)==1:
                    _,s,h,f,_=other[0];S|=s;H|=h;D|=f
            pa=[0]*len(stream);pb=pa.copy();keep=[]
            for opt in g:
                local,s,h,f,_=opt
                if s&S or h&D or f&H:continue
                route=path(a,b,local,d)
                if route is None:continue
                keep.append(opt)
                for i,(u,v) in enumerate(route):pa[i]|=u;pb[i]|=v
            if not keep:
                assert truth is None
                return dict(excluded=True,sweep=sweep+1,trace=trace)
            gs[j]=keep;a,b=pa,pb
            if truth is not None:
                assert all((b[i] if hit else a[i])&(1<<z) for i,(z,hit) in enumerate(truth))
        after=(sum(v.bit_count() for v in a+b),sum(map(len,gs)))
        trace.append(after)
        if after==before:break
    return dict(excluded=False,trace=trace)

if __name__=="__main__":
    idx=old["repeat_positions"]["indices"];res=[];control=[]
    for case in old["joint"]:
        v=case["result"];root=v["root"];rng=random.Random(case["raw"])
        ct=[];truth=[];z=0
        for t in range(117):
            h=0 if t%11==4 else rng.choice(v["heads"])
            ct.append(root[(z+h)%83]);truth.append((z,h==0));z=(z+1+55*(h==0))%83
        control.append(screen(case["raw"],55,idx,ct,truth))
    for _,p,t,d in old["repeat_positions"]["survivors"]:
        assert p==1
        rec=screen(t+1,d,idx,data["E2"][1:])
        res.append(dict(raw=t+1,delta=d,**rec))
    print("excluded",sum(r["excluded"] for r in res),"of",len(res),"survivors",[(r["raw"],r["delta"]) for r in res if not r["excluded"]],flush=True)
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=res,controls=control,scope="E1/W1 body one trigger total, W1 12 repeated positions, full common-root E2 raw[1,118); arbitrary E2 triggers. Previously exposed. Marginal phase paths necessary only.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prior,Path(__file__))})))
