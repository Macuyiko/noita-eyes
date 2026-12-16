"""Join exact four-event panel schedules and all six unbudgeted preceding reads."""
import hashlib
import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from wheel_joint_repeats import allmask,ordinary,rotate,match,shifts,windows,rows,fit,links

here=Path(__file__).resolve().parent
wide=[windows[0],rows["E2"][29:98]]
def schedules(ct,b,k,pre=()):
    dom={}
    def backwards(i,s,chosen):
        if i<0:
            if match(dom):yield s,tuple(sorted(chosen)),dom.copy()
            return
        c=pre[i];old=dom.get(c,allmask)
        for jump,event in ((42,False),(b,True)):
            before=(s-jump)%83
            m=old&((1<<before) if event else ordinary[before])
            if not m:continue
            dom[c]=m
            yield from backwards(i-1,before,chosen+(i,) if event else chosen)
        if old==allmask:dom.pop(c,None)
        else:dom[c]=old
    def rec(t,s,events):
        need=k-len(events)
        if need>len(ct)-t:return
        if t==len(ct):
            for entry,prefix,m in backwards(len(pre)-1,0,()):
                yield events,prefix,entry,m
            return
        c=ct[t];old=dom.get(c,allmask)
        normal=old&ordinary[s]
        if normal:
            dom[c]=normal
            yield from rec(t+1,(s+42)%83,events)
        if need and old&(1<<s):
            dom[c]=1<<s
            yield from rec(t+1,(s+b)%83,events+(t,))
        if old==allmask:dom.pop(c,None)
        else:dom[c]=old
    yield from rec(0,0,())

def scan(b):
    results={}
    for nw in (1,2,3,4):
        ne=4-nw
        right=list(schedules(windows[1],b,ne,rows["E2"][29:35]))
        counts=[0,0];witness=[None,None];trials=0;configs=[]
        if right:
            for w,_,_,left in schedules(windows[0],b,nw):
                for e,prefix,entry,rd in right:
                    for d in shifts(left,rd):
                        trials+=1
                        joint=left.copy()
                        for c,mask in rd.items():joint[c]=joint.get(c,allmask)&rotate(mask,d)
                        if not match(joint):continue
                        configs.append([w,e,prefix,d,entry])
                        origins=[0,(entry+d)%83]
                        events={(0,t) for t in w}|{(1,t) for t in prefix}|{(1,t+6) for t in e}
                        for i,ties in enumerate(([],[((0,14),(0,44))])):
                            if i==0 and witness[i] is not None:key=True
                            else:key=fit(wide,ties,b,events,origins)
                            if key is not None:
                                counts[i]+=1
                                if witness[i] is None:witness[i]=dict(events=sorted(events),origins=origins,chart=key)
        results[str(nw)]=dict(count=counts,witness=witness,domain=trials,configs=configs)
    return 2*b,results

if __name__=="__main__":
    import sys
    rates=list(map(int,sys.argv[1:])) or list(range(2,83,2))
    # Recover the known slots/schedule of a physical two-part fixture with
    # unbudgeted prior events, using the same generator and rotation convention.
    rng=random.Random(1717);deck=rng.sample(range(83),83)
    p=[0 if i in (0,3,8,11) else rng.randrange(1,42) for i in range(15)]
    s=13;plant=[]
    for h in p:plant.append(deck[(s+h)%83]);s=(s+(12 if h==0 else 42))%83
    assert any(e==(2,5) and f==(0,3) for e,f,_,_ in schedules(plant[6:],12,2,plant[:6]))
    with ProcessPoolExecutor(max_workers=8) as pool:out=dict(pool.map(scan,[q//2 for q in rates]))
    print([(q,[sum(v["count"][i] for v in r.values()) for i in (0,1)]) for q,r in out.items()],flush=True)
    out["scope"]="W1 raw[30,90), E2 raw[29,98), independent relative entry rotations, four exceptions total counted only in W1[30,90) and E2[35,98). All six other E2 reads free. Enumerated all schedules at recorded rates. Count includes actual preceding event sites. Tied variant only W1 raw44=74. No plaintext source."
    out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (here.parent/"data/corpus.json",here/"wheel_joint_repeats.py",here/"wheel_repeat_sites.py",Path(__file__))}
    dest=Path(__file__).with_suffix(".json") if len(rates)==41 else here/("wheel_four_q"+"-".join(map(str,rates))+".json")
    dest.write_text(json.dumps(out))
