"""Joint start-slot matching for low-exception schedules and arbitrary parity offsets."""
import hashlib
import itertools
import json
from pathlib import Path

here=Path(__file__).resolve().parent
source=here/"saturated_power_steps.json"
corpus=here.parent/"data/corpus.json"
raw={n:r[1:] for n,r in json.loads(corpus.read_bytes())["full"].items()}
powers=json.loads(source.read_bytes())
universe=(1<<83)-1

def chart(ct,q,events):
    domain={}
    phase=0
    for t,c in enumerate(ct,1):
        marked=t in events
        mask=(1<<((82-phase)%83)) if marked else sum(1<<((h-phase)%83) for h in range(0,82,2))
        domain[c]=domain.get(c,universe)&mask
        phase=(phase+(q if marked else 1))%83
    return domain

def match(domain):
    owner={}
    def place(c,seen):
        mask=domain[c]
        while mask:
            bit=mask&-mask;mask-=bit
            if bit in seen:continue
            seen.add(bit)
            if bit not in owner or place(owner[bit],seen):
                owner[bit]=c
                return True
        return False
    for c in sorted(domain,key=lambda c:domain[c].bit_count()):
        if not place(c,set()):return None
    return {c:h.bit_length()-1 for h,c in owner.items()}

def joint(q,candidates):
    panels=sorted((n for n in raw if candidates[n]),key=lambda n:len(candidates[n]))
    charts={n:[(s,chart(raw[n],q,s)) for s in sorted(candidates[n],key=len)] for n in panels}
    remaining=[0]*(len(panels)+1)
    for i in reversed(range(len(panels))):
        remaining[i]=remaining[i+1]+3-len(charts[panels[i]][0][0])
    best=-1;winner=None
    def visit(i,saved,domains,path):
        nonlocal best,winner
        if saved+remaining[i]<=best:return
        if i==len(panels):
            best=saved;winner=(path.copy(),match(domains))
            return
        n=panels[i]
        for s,one in charts[n]:
            gain=3-len(s)
            if saved+gain+remaining[i+1]<=best:break
            merged=domains.copy()
            for c,mask in one.items():
                mask&=merged.get(c,universe)
                if not mask:break
                merged[c]=mask
            else:
                if match(merged) is not None:
                    path[n]=s
                    visit(i+1,saved+gain,merged,path)
                    del path[n]
        visit(i+1,saved,domains,path)
    visit(0,0,{}, {})
    path,positions=winner
    for n,events in path.items():
        phase=0
        for t,c in enumerate(raw[n],1):
            h=(positions[c]+phase)%83
            assert h%2==0 and (h==82)==(t in events)
            phase+=q if h==82 else 1
    return dict(bound=27-best,schedules=path,slots=positions)

def phase_offsets():
    sightings=[(i,t%2,c) for i,r in enumerate(raw.values()) for t,c in enumerate(r)]
    best=0;pairs=set();hist={}
    for rest in itertools.product((0,1),repeat=8):
        flips=(0,)+rest
        parity=[set() for _ in range(83)]
        for i,p,c in sightings:parity[c].add(p^flips[i])
        a=[c for c,s in enumerate(parity) if s=={0}]
        b=[c for c,s in enumerate(parity) if s=={1}]
        cap=2*min(len(a),len(b))
        best=max(best,cap);hist[cap]=hist.get(cap,0)+1
        pairs.update(tuple(sorted((x,y))) for x in a for y in b)
    return dict(max_even=best,pairs=sorted(pairs),hist=hist)

out={q:joint(int(q),rec) for q,rec in powers["grid"].items()}
out["rotations"]=phase_offsets()
print(min(v["bound"] for v in out.values() if "bound" in v),out["rotations"])
out["scope"]="Full raw[1,end), common initial chart; exact optimization of sum of min(panel exceptions,3) with constraints only on panels using <=2. Other panels freely charged three. Optimal chart replayed on each included panel. Separate parity bound for initial decks differing only by powers of A."
out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,corpus,Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
