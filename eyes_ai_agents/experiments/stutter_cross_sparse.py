"""Check the seven residual E2 gap tapes with exact root/head disjointness."""
import hashlib,json
from pathlib import Path
from collections import defaultdict
from stutter_cross_cut import run,components,valid,mask,rot
from stutter_weak_phase import data,old,src,prior
here=Path(__file__).parent
def check(rows,raw,d,idx,sel,bits):
    w=rows["W1"];e=rows["E2"];count=bits.bit_count()
    phase=lambda t:t-1+d*(t>raw)
    edges=[(w[34+k],w[64+k],phase(64+k)-phase(34+k)) for k in idx]
    edges.extend((w[30+k],e[35+k],5+d*count) for k in sel)
    gs=components(edges)
    if gs is None:return
    obs=defaultdict(list)
    for name in ("W1","E1","E2"):
        z=0
        for t,c in enumerate(rows[name][1:57] if name=="E2" else rows[name][1:],1):
            hit=(name=="W1" and t==raw) or (name=="E2" and 25<=t<35 and bits>>(t-25)&1)
            obs[c].append((z,hit));z=(z+1+d*hit)%83
    opts=[]
    for rel in gs:
        if not any(obs[c] for c in rel):continue
        reads={((v-z)%83,hit) for c,v in rel.items() for z,hit in obs[c]}
        used=mask(i for i,_ in reads);dest=mask((i-1-d*h)%83 for i,h in reads)
        if used&dest:return
        choices=[]
        for x in range(83):
            if any(((v+x)%83==0)!=bool(hit) for v,hit in reads):continue
            occ=rot(mask(rel.values()),x);h=rot(used,x);f=rot(dest,x)
            if h & (1<<((-1-d)%83)) or f&1:continue
            choices.append((occ,h,f,x))
        opts.append((rel,choices))
    nodes=0
    def search(groups,S,H,F,assign):
        nonlocal nodes
        nodes+=1
        if not groups:return assign
        best=None
        for i in groups:
            possible=[(s,h,f,x) for s,h,f,x in opts[i][1] if not(s&S or h&F or f&H)]
            if not possible:return
            if best is None or len(possible)<len(best[1]):best=(i,possible)
        i,choices=best
        for s,h,f,x in choices:
            sol=search(groups-{i},S|s,H|h,F|f,{**assign,i:x})
            if sol is not None:return sol
    found=search(set(range(len(opts))),0,1,1<<((-1-d)%83),{})
    if found is None:return dict(feasible=False,nodes=nodes)
    root=[None]*83
    for i,x in found.items():
        for c,r in opts[i][0].items():root[(x+r)%83]=c
    empty=iter(sorted(set(range(83))-set(root)))
    root=[v if v is not None else next(empty) for v in root]
    words=[]
    for row in [rows["E1"][1:],w[1:],e[1:57]]:
        deck=root.copy();word=[]
        for c in row:
            v=deck.index(c);word.append(v);n=1+d*(v==0);deck=deck[n:]+deck[:n]
        words.append(word)
    H=set(sum(words,[]))
    assert all((h-1-d*(h==0))%83 not in H for h in H)
    assert 0 not in words[0] and [i+1 for i,h in enumerate(words[1]) if h==0]==[raw]
    assert [i+1 for i,h in enumerate(words[2]) if h==0]==[25+i for i in range(10) if bits>>i&1]
    assert all(words[1][33+k]==words[1][63+k] for k in idx)
    assert all(words[1][29+k]==words[2][34+k] for k in sel)
    return dict(feasible=True,nodes=nodes,root=root,heads=sorted(H))
if __name__=="__main__":
    import random
    idx=old["repeat_positions"]["indices"];path=here/"stutter_cross_cut.json"
    sparse=json.loads(path.read_bytes())["sparse"][-1]
    controls=[]
    for case in old["joint"]:
        v=case["result"];root=v["root"];rng=random.Random(case["raw"])
        gap=[rng.choice(v["heads"]) for _ in range(10)];gap[3]=0
        word=v["words"][0][:24]+gap+v["words"][1][29:51]
        z=0;c=[]
        for h in word:c.append(root[(z+h)%83]);z=(z+1+55*(h==0))%83
        bits=sum(1<<j for j,h in enumerate(gap) if h==0)
        rec=check({**data,"E2":[-1]+c},case["raw"],55,idx,sparse["indices"],bits)
        assert rec and rec["feasible"];controls.append(rec)
    res=[]
    for raw,d in sparse["survivors"]:
        for v in run(data,raw,d,idx,22,True,False,sparse["indices"]):
            for bits in v["passing"]:
                rec=check(data,raw,d,idx,sparse["indices"],bits)
                res.append(dict(raw=raw,delta=d,bits=bits,**rec))
    print([(r["raw"],r["bits"],r["feasible"],r["nodes"]) for r in res],flush=True)
    files=(Path(__file__),here/"stutter_cross_cut.py",here/"stutter_weak_phase.py",src,prior,path)
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(records=res,controls=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
