"""Exact completion test on fixed opening-label locations; follow initial slot identities."""
import json
from hashlib import sha256
from pathlib import Path
from itertools import permutations

def extend(root, fixed, words, n, stride, spin, width):
    starts={c:i for i,c in enumerate(root) if c in fixed}
    trials=0
    def run(mapping):
        nonlocal trials
        trials+=1
        used=set(mapping.values())
        domains={}
        for word in words:
            slots=list(range(n))
            for c in word:
                if c not in mapping:
                    allowed=set(slots[:width])-used
                    domains[c]=domains.get(c,allowed)&allowed
                    break
                i=slots.index(mapping[c])
                if i>=width:return None
                j=(i+stride)%n
                slots[i],slots[j]=slots[j],slots[i]
                slots=slots[-spin:]+slots[:-spin]
        if not domains:return mapping
        c=min(domains,key=lambda x:len(domains[x]))
        for pos in sorted(domains[c]):
            result=run({**mapping,c:pos})
            if result is not None:return result
        return None
    ans=run(starts)
    return dict(possible=ans is not None,nodes=trials,assignment=ans)

def oracle():
    n=5;root=list(range(n))
    witnesses=[]
    for p in permutations(root[1:]):
        d=[0,*p];ws=set()
        for i in range(2):
            a=d.copy()
            c=a[i];j=(i+1)%n;a[i],a[j]=a[j],a[i];a=a[-1:]+a[:-1]
            ws.update((c,k) for k in a[:2])
        witnesses.append(ws)
    from itertools import product
    for a,b in product(product(root,repeat=2),repeat=2):
        assert extend(root,{0},[a,b],5,1,1,2)["possible"]==any(a in w and b in w for w in witnesses)

if __name__=="__main__":
    oracle()
    here=Path(__file__).parent
    files=[here.parent/"data/corpus.json",here/"naugam_joint_opening_guard.json",Path(__file__)]
    rows=json.loads(files[0].read_bytes())["full"]
    root=json.loads(files[1].read_bytes())["results"]["eyes"]["physical_deck"]
    ends={"E1":50,"W1":50,"E4":43,"E5":43}
    fixed={c for name,e in ends.items() for c in rows[name][1:e]}
    results={}
    for group in [[n] for n in ends]+[list(ends)]:
        for extra in range(1,1+max(len(rows[n])-ends[n] for n in group)):
            res=extend(root,fixed,[rows[n][1:ends[n]+extra] for n in group],83,33,8,41)
            results['/'.join(group),extra]=res
            if not res["possible"]:break
    print([(k,v["nodes"]) for k,v in results.items() if not v["possible"]])
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(result={str(k):v for k,v in results.items()},fixed=sorted(fixed),coordinates="Common reset at raw1; four training stops exclusive E1/W1=50, E4/E5=43; extra extends each selected stop equally. Previously exposed.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
