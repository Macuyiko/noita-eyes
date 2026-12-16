from naugam_stutter_edits import fit,here,rows,src
from collections import Counter
from pathlib import Path
import hashlib,json,itertools,random
def plant():
    rng=random.Random(1446)
    n=30
    ds=rng.sample(range(1,83),2)
    D,S=ds
    base=rng.sample(range(83),83)
    decks=[base.copy(),base.copy()]
    tracks=[[],[]]
    edits=(0,8,17,24)
    for t in range(n):
        u=rng.randrange(37)
        v=rng.choice([z for z in range(37) if z!=u]) if t in edits else u
        for i,h in enumerate((u,v)):
            deck=decks[i]
            tracks[i].append(deck[h])
            q=(h+D)%83;deck[h],deck[q]=deck[q],deck[h]
            decks[i]=deck[-S:]+deck[:-S]
    assert fit(*tracks,edits,timeout=5000)[0]=='sat'
plant()
a,b=rows['E1'][:50],rows['W1'][:50]
res=[]
for extra in itertools.combinations(range(26,37),4):
    edits=(0,25)+extra
    r=fit(a,b,edits)
    res.append((edits,r))
print(Counter(r[0] for _,r in res),[e for e,r in res if r[0]=='sat'][:8])
(here/'naugam_stutter_reunion.json').write_text(json.dumps(dict(results=res,coords='raw0 E1/W1[0:50); shared heads [1:25); five substituted body cells by raw36 inclusive, arbitrary successive partner choices',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__),here/'naugam_stutter_edits.py')})))
