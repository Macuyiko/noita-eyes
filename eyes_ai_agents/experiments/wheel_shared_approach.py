"""Use the common raw1:25 history to join both local entry phases exactly."""
import hashlib
import itertools
import json
import random
from pathlib import Path
from wheel_joint_repeats import allmask,corpus,domains,match,ordinary,rotate,rows,windows

here=Path(__file__).resolve().parent
prior=here/"wheel_joint_single_ties.json"
configs=json.loads(prior.read_bytes())["configurations"]

def chart_of(dom):
    owner={}
    def place(c,seen):
        x=dom[c]
        while x:
            bit=x&-x;x-=bit
            if bit in seen:continue
            seen.add(bit)
            if bit not in owner or place(owner[bit],seen):
                owner[bit]=c;return True
        return False
    for c in sorted(dom,key=lambda c:dom[c].bit_count()):
        if not place(c,set()):return None
    return {c:bit.bit_length()-1 for bit,c in owner.items()}

def extend(row,b,endpoint,dom,stop=None):
    def visit(i,s,d):
        if i<0:
            if stop is None or s==stop:yield s,d
            return
        if stop is not None:
            need=(s-stop-42*(i+1))*pow(b-42,-1,83)%83
            if need>i+1:return
        c=row[i]
        for jump,special in ((42,False),(b,True)):
            before=(s-jump)%83
            allowed=(1<<before) if special else ordinary[before]
            mask=d.get(c,allmask)&allowed
            if mask:
                new=d.copy();new[c]=mask
                if match(new):yield from visit(i-1,before,new)
    yield from visit(len(row)-1,endpoint,dom)

def test(local,prefix,left,right,config):
    q,w,e,d=config;b=q//2
    count=(d-42*(len(right)-len(left)))*pow(b-42,-1,83)%83
    options=[k for k in range(-len(left),len(right)+1) if k%83==count]
    if not options:return dict(stage="count")
    dom=domains(local[0],b,w)
    for c,mask in domains(local[1],b,e).items():
        dom[c]=dom.get(c,allmask)&rotate(mask,d)
    assert match(dom)
    joined=0
    for fork,d1 in extend(left,b,0,dom):
        for _,d2 in extend(right,b,d,d1,fork):
            joined+=1
            for root,d3 in extend(prefix,b,fork,d2):
                chart=chart_of(d3);assert chart
                for tail,inside,events,entry in zip((left,right),local,(w,e),(0,d)):
                    phase=root
                    for i,c in enumerate(list(prefix)+list(tail)+list(inside)):
                        if i==len(prefix)+len(tail):assert phase==entry
                        h=(chart[c]-phase)%83
                        assert h<=41
                        if i>=len(prefix)+len(tail):
                            assert (h==0)==(i-len(prefix)-len(tail) in events)
                        phase=(phase+(b if h==0 else 42))%83
                return dict(stage="replay",root=root,chart=chart)
    return dict(stage="prefix" if joined else "fork",fork_paths=joined)

def plant():
    rng=random.Random(1716)
    deck=rng.sample(range(83),83)
    common=[rng.randrange(42) for _ in range(24)]
    arms=[[0,1,2,0,5],[2,3,4,0,6,7,8,9,10,0]]
    local=[[rng.randrange(1,42) for _ in seq] for seq in windows]
    local[0][31]=local[1][12]=local[1][39]=0
    roots=[];cipher=[]
    for arm,body in zip(arms,local):
        s=0;vals=[]
        for i,h in enumerate(common+arm+body):
            if i==len(common)+len(arm):roots.append(s)
            vals.append(deck[(s+h)%83]);s=(s+(12 if h==0 else 42))%83
        cipher.append(vals)
    conf=[24,[31],[12,39],(roots[1]-roots[0])%83]
    result=test([cipher[0][29:],cipher[1][34:]],cipher[0][:24],cipher[0][24:29],cipher[1][24:34],conf)
    assert result["stage"]=="replay"
    return conf

assert rows["W1"][1:25]==rows["E2"][1:25] and rows["W1"][25]!=rows["E2"][25]
results=[test(windows,rows["W1"][1:25],rows["W1"][25:30],rows["E2"][25:35],c) for c in configs]
out=dict(configurations=configs,results=results,plant=plant(),
    scope="W1 raw[1,90) and E2 raw[1,98), common chart and common body start. Budget three applies only to inner W1[30,90),E2[35,98). All earlier exceptions unrestricted. No plaintext ties. Exhaust every fork path unless a physical replay is found. Retrospective.",
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prior,corpus,here/"wheel_joint_repeats.py",Path(__file__))})
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print({stage:sum(r["stage"]==stage for r in results) for stage in ("count","fork","prefix","replay")})
