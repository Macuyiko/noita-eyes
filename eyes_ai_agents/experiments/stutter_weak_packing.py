"""Branch on trigger reads and keep all compatible rotations of each unpinned component."""
import json
import hashlib
from pathlib import Path
from stutter_weak_phase import ALL,rot,mask,parts,old,data,src,prior

def physical_tapes(raw,d,idx,stream,cap,limit,known=None):
    cards=sorted(set(stream)|set(data["E1"][1:])|set(data["W1"][1:]))
    opts=parts(raw,d,idx,cards)
    comp={};state=[];S=0;H=1;F=1<<((-1-d)%83)
    for j,g in enumerate(opts):
        if not g:return dict(nodes=0,ended=True,leaves=[],max_depth=0)
        local,slots,heads,forbid,x=g[0]
        # All rotations below are relative to the first admissible placement.
        offsets=[(v[-1]-x)%83 for v in g]
        bits=mask(offsets)
        for c,(_,poss) in zip(cards,local):
            if poss.bit_count()==1:comp[c]=(j,poss.bit_length()-1)
        heads=forbid=0
        for name in ("E1","W1"):
            for t,c in enumerate(data[name][1:],1):
                if c not in comp or comp[c][0]!=j:continue
                z=t-1+d*(name=="W1" and t>raw);hit=name=="W1" and t==raw
                v=(comp[c][1]-z)%83
                heads|=1<<v;forbid|=1<<((v-1-d*hit)%83)
        pin=0 if len(g)==1 else None
        if pin is not None:
            if slots&S or heads&F or forbid&H:return dict(nodes=0,ended=True,leaves=[],max_depth=0)
            S|=slots;H|=heads;F|=forbid
        state.append((slots,heads,forbid,bits,pin))
    nodes=deep=0;leaves=[]
    def pack(todo,S,H,F,assign):
        if not todo:return assign
        best=None
        for j in todo:
            slots,a,b,bits,_=state[j]
            opts=[]
            while bits:
                bit=bits&-bits;bits-=bit;x=bit.bit_length()-1
                s,h,f=rot(slots,x),rot(a,x),rot(b,x)
                if not(s&S or h&F or f&H):
                    opts.append((x,s,h,f))
                    if best is not None and len(opts)>=len(best[1]):break
            if not opts:return
            if best is None or len(opts)<len(best[1]):best=(j,opts)
        j,opts=best
        for x,s,h,f in opts:
            ans=pack(todo-{j},S|s,H|h,F|f,{**assign,j:x})
            if ans is not None:return ans
    def witness(hits,S,H,F):
        fixed={j:v[-1] for j,v in enumerate(state) if v[-1] is not None}
        assign=pack(set(range(len(state)))-fixed.keys(),S,H,F,fixed)
        if assign is None:return
        root=[None]*83
        for c,(j,r) in comp.items():root[(r+assign[j])%83]=c
        unused=iter(sorted(set(range(83))-set(root)))
        root=[v if v is not None else next(unused) for v in root]
        words=[]
        for ct in (data["E1"][1:],data["W1"][1:],stream):
            deck=root.copy();word=[]
            for c in ct:
                h=deck.index(c);word.append(h);cut=1+d*(h==0)
                deck=deck[cut:]+deck[:cut]
            words.append(word)
        H=set(sum(words,[]))
        assert not any((h-1-d*(h==0))%83 in H for h in H)
        assert not 0 in words[0] and [i+1 for i,h in enumerate(words[1]) if h==0]==[raw]
        assert all(words[1][33+k]==words[1][63+k] for k in idx)
        assert tuple(i+1 for i,h in enumerate(words[2]) if h==0)==hits
        leaves.append(dict(hits=hits,root=root,heads=sorted(H),key_hash=hashlib.sha256(repr((root,sorted(H),d)).encode()).hexdigest()))

    last=[0]*len(state)
    def viable(S,H,F):
        for j,(slots,a,b,bits,pin) in enumerate(state):
            if pin is not None:continue
            x=last[j]
            if bits>>x&1 and not(rot(slots,x)&S or rot(a,x)&F or rot(b,x)&H):continue
            while bits:
                bit=bits&-bits;bits-=bit;x=bit.bit_length()-1
                if not(rot(slots,x)&S or rot(a,x)&F or rot(b,x)&H):
                    last[j]=x;break
            else:return False
        return True
    def visit(i,z,S,H,F,hits):
        nonlocal nodes,deep
        nodes+=1;deep=max(deep,i)
        if i==len(stream):
            witness(hits,S,H,F);return
        j,r=comp[stream[i]];saved=state[j]
        slots,heads,forbid,bits,pin=saved
        v=(r-z)%83;vb=1<<v
        for hit in (False,True):
            if known is not None and hit!=(i+1 in known):continue
            if hit and len(hits)>=cap:continue
            u=(v-1-d*hit)%83;ub=1<<u
            if vb&forbid or ub&heads:continue
            a=heads|vb;b=forbid|ub
            forced=(-v)%83
            if pin is not None:
                if (pin==forced)!=hit:continue
                h=rot(vb,pin);f=rot(ub,pin)
                if h&F or f&H:continue
                ns,nh,nf=S,H|h,F|f
                nxt=(slots,a,b,bits,pin)
            else:
                possible=bits & ((1<<forced) if hit else (ALL^(1<<forced)))
                # Both the special destination and the trigger head are global.
                possible&=ALL^(1<<((-1-d-v)%83))
                possible&=ALL^(1<<((-u)%83))
                # Slots already occupied by anchored components, plus their
                # readable/destination masks, rule out rotations.
                filtered=0
                while possible:
                    bit=possible&-possible;possible-=bit;x=bit.bit_length()-1
                    if rot(slots,x)&S or rot(a,x)&F or rot(b,x)&H:continue
                    filtered|=bit
                if not filtered:continue
                if filtered.bit_count()==1:
                    x=filtered.bit_length()-1
                    ns,nh,nf=S|rot(slots,x),H|rot(a,x),F|rot(b,x)
                    nxt=(slots,a,b,filtered,x)
                else:
                    ns,nh,nf=S,H,F
                    nxt=(slots,a,b,filtered,None)
            state[j]=nxt
            if (ns,nh,nf)==(S,H,F) or viable(ns,nh,nf):visit(i+1,(z+1+d*hit)%83,ns,nh,nf,hits+((i+1,) if hit else ()))
            state[j]=saved
            if nodes>=limit or leaves:return
    visit(0,0,S,H,F,())
    return dict(nodes=nodes,ended=nodes<limit and not leaves,leaves=leaves,max_depth=deep)


if __name__=="__main__":
    import random
    idx=old["repeat_positions"]["indices"];records=[];controls=[]
    for case in old["joint"]:
        v=case["result"];root=v["root"];z=0;ct=[];truth=[];rng=random.Random(case["raw"])
        for t in range(64):
            h=0 if t in (24,46) else rng.choice([q for q in v["heads"] if q])
            if not h:truth.append(t+1)
            ct.append(root[(z+h)%83]);z=(z+1+55*(h==0))%83
        r=physical_tapes(case["raw"],55,idx,ct,2,50000,truth)
        assert r["leaves"];controls.append(r)
    for _,p,t,d in old["repeat_positions"]["survivors"]:
        r=physical_tapes(t+1,d,idx,data["E2"][1:],117,500000)
        records.append(dict(raw=t+1,delta=d,**r))
        print(t+1,d,r["nodes"],r["ended"],len(r["leaves"]),r["max_depth"],flush=True)
        files=(Path(__file__),Path(__file__).with_name("stutter_weak_phase.py"),src,prior)
        Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=records,controls=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
