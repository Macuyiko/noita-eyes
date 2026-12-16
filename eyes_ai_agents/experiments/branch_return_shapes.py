"""Compare repeated-card return shapes across five branches, with no label arithmetic."""
import json, random, hashlib, statistics
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
P=Path(__file__)
C=Path("data/corpus.json")
rows=json.loads(C.read_bytes())["full"]
branches=["W1","W2","E3","W3","E5"]
data=[rows[b][25:] for b in branches]
def score(panels):
    seen=Counter()
    pairs=triples=lap=0
    n=m=opps=0
    for panel in panels:
        times=defaultdict(list)
        for t,c in enumerate(panel):times[c].append(t%83)
        curr=Counter()
        for ts in times.values():
            lap+=len(ts)-len(set(ts))
            ts=sorted(set(ts))
            for a,b in combinations(ts,2):
                k=min(b-a,83-b+a)
                pairs+=seen[k];curr[k]+=1;n+=1
            for a,b,c in combinations(ts,3):
                x,y,z=b-a,c-b,83+a-c
                k=min((x,y,z),(y,z,x),(z,x,y))
                triples+=seen[k];curr[k]+=1;m+=1
        opps+=n*sum(v for k,v in curr.items() if isinstance(k,int)) - sum(v for k,v in curr.items() if isinstance(k,int))**2
        seen.update(curr)
    return [pairs,triples,lap,n,m,round(10000*pairs/opps,4) if opps else 0]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
r=random.Random(2122)
report=dict(coordinates="zero based, header inclusive [25,end)",branches=branches,
    hashes={str(p):digest(p) for p in [P,C]},seed=2122,fields=["pair_votes","triple_votes","lap","pairs","triples","pair_matches_per_10000"],
    score=score(data),samples=2000,results={})
assert score([[0,1,0,0],[2,2,3,2]])[:2]==[3,0]
assert score([[0,1,0,0],[3,2,1,2,2]])[:2]==[3,1]
assert score(data)==score([[(7*x+idx)%83 for x in v] for idx,v in enumerate(data)])
def layout(k):
    # Uniform circular gaps >=2 via stars and bars, then random letter assignment.
    cuts=[-1]+sorted(r.sample(range(82-k),k-1))
    slots=[(j+1+x) for j,x in enumerate(cuts)]
    assert slots[0]==0 and max(slots)<=81
    r.shuffle(slots)
    return slots
for lang,src in [('en','english_grimm_source/en_space.txt'),('fi','lumikki_rank_source/fi_space.normalized.txt')]:
    p=P.parent/src
    report["hashes"][src]=digest(p)
    for spaced in (True,False):
        s=' '.join(p.read_text(encoding="utf8").split())
        if not spaced:s=s.replace(" ","")
        alpha=sorted(set(s))
        text=list(map(alpha.index,s))
        for mode in ("rotation","one_cut","independent","independent_cut"):
            scores=[];keys=hashlib.sha256()
            for rep in range(report['samples']):
                h=layout(len(alpha))
                panels=[]
                for row in data:
                    if mode.startswith("independent"):h=layout(len(alpha))
                    n=len(row)
                    a=r.randrange(len(text)-n+1)
                    cut=r.randrange(1,n) if mode.endswith("cut") else n
                    perm=r.sample(range(83),83)
                    keys.update(bytes(h+perm+[cut])+a.to_bytes(4,"little"))
                    labels=[(t+h[x])%83 for t,x in enumerate(text[a:a+n])]
                    labels[cut:]=[perm[x] for x in labels[cut:]]
                    panels.append(labels)
                scores.append(score(panels))
            key=f"{lang}_{spaced}_{mode}"
            report["results"][key]=dict(key_stream=keys.hexdigest(),median=[statistics.median(v) for v in zip(*scores)],
                le=[sum(i<=j for i in v) for v,j in zip(zip(*scores),report["score"])],
                ge=[sum(i>=j for i in v) for v,j in zip(zip(*scores),report["score"])])
print(report['score'])
for k,v in report['results'].items():print(k,v['median'],v['le'],v['ge'])
P.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')

