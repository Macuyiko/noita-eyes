"""Census of third-panel repeat predictions with intact raw ciphertext as distractors."""
from collections import defaultdict,Counter
from itertools import combinations,product
import hashlib,json
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']
focal={'E4':68,'E5':69,'W4':71}
def signature(seq):
    seen={}
    return tuple(seen.setdefault(v,i) for i,v in enumerate(seq))
def anchors(seq):
    return frozenset((i,j) for j in range(len(seq)) for i in range(j) if seq[i]==seq[j])
def windows(n):
    for name,row in rows.items():
        for i in range(len(row)-n+1):
            yield name,i,tuple(row[i:i+n])
L=30
all_windows=list(windows(L))
target=[seq for name,i,seq in all_windows if focal.get(name)==i]
assert len(set(map(signature,target)))==1
edges=sorted(anchors(target[0]))
assert all(anchors(x)==set(edges) for x in target)
matches={}
for n in range(1,len(edges)+1):
    for batch in combinations(edges,n):
        locs=[(name,i) for name,i,seq in all_windows if all(seq[a]==seq[b] for a,b in batch)]
        matches[batch]=locs
unique=[batch for batch,locs in matches.items() if set(locs)==set(focal.items())]
minimal=[batch for batch in unique if not any(set(other)<set(batch) for other in unique)]
def census(length):
    buckets=defaultdict(list)
    for name,i,w in windows(length):
        sig=signature(w)
        if length-len(set(sig))>=5:buckets[sig].append((name,i,w))
    triples=[]
    for sig,items in buckets.items():
        for p in combinations(items,3):
            if len({n for n,i,w in p})!=3:continue
            if any(any(a==b for a,b in zip(x[2],y[2])) for x,y in combinations(p,2)):continue
            triples.append(dict(locations=[(n,i) for n,i,w in p],redundancy=length-len(set(sig))))
    return triples
c=census(30)
# Search the entire corpus over every larger length; short subsequences of
# equality patterns do not always retain the five required repeats.
longest=0
longest_hits=[]
length_counts={}
for k in range(30,sorted(map(len,rows.values()))[-3]+1):
    cc=c if k==30 else census(k)
    length_counts[k]=len(cc)
    if cc:longest=k;longest_hits=cc
print(edges,'singleton counts',[len(matches[(e,)]) for e in edges])
print('minimum',minimal,'census',len(c),'longest',longest,longest_hits[:5])
print('extrapolation',[(e,[(name,i) for name,i,seq in all_windows if all(seq[a]==seq[b] for a,b in edges if (a,b)!=e)][:12]) for e in edges])
report=dict(coords='raw0 full corpus. Focal length30 windows previously exposed. Positive anchors only; census exact signature, three distinct panels and pointwise different labels, >=5 redundant positions.',
    windows=len(all_windows),edges=edges,anchor_counts=[dict(selected=b,count=len(v)) for b,v in matches.items()],
    minimal_unique=minimal,census_30=c,longest=longest,longest_hits=longest_hits,length_counts=length_counts,
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})
(here/'triple_anchor_census.json').write_text(json.dumps(report,indent=2))
