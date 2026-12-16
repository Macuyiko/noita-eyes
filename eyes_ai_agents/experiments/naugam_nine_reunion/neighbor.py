"""Check both local fits by actual emission and test every single root transposition."""
import hashlib
import itertools
import json
from check import HERE,ROOT,replay
raw=json.loads((ROOT/'data/corpus.json').read_text())['full']
rows=[r[:50 if i<2 else 6] for i,r in enumerate(raw.values())]
records=json.loads((HERE/'repair.json').read_text())
def words(key):
    w=[replay(key,r) for r in rows]
    if not all(len(a)==len(b) for a,b in zip(w,rows)):
        return None
    return w
def verify(key,w):
    assert sorted(key)==list(range(83))
    for r,word in zip(rows,w):
        deck=key.copy()
        for c,h in zip(r,word,strict=True):
            assert 0<=h<41 and deck[h]==c
            j=(h+33)%83
            deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-8:]+deck[:-8]
out={}
for policy in ('equal','different'):
    original=records['actual_'+policy]
    key=original['key']
    assert words(key)==original['words']
    verify(key,original['words'])
    count=0
    patterns={}
    pair=None
    best=None
    for i,j in itertools.combinations(range(83),2):
        k=key.copy()
        k[i],k[j]=k[j],k[i]
        w=words(k)
        if w is None:
            continue
        count+=1
        mask=tuple(t for t in range(37,50) if w[0][t]!=w[1][t])
        patterns[str(mask)]=patterns.get(str(mask),0)+1
        changes=[(n,t) for n,(a,b) in enumerate(zip(original['words'],w))
                 for t,(x,y) in enumerate(zip(a,b)) if x!=y]
        rank=(sum(n>=2 or t<41 for n,t in changes),len(changes))
        if bool(mask)!=(policy=='different') and (best is None or rank<best):
            best=rank
            verify(k,w)
            pair=dict(changes=changes,slots=[i,j],labels=[key[i],key[j]],key=k,words=w,mask=mask,
                      key_sha256=hashlib.sha256(bytes(k)).hexdigest(),
                      first_illegal_raw=[len(replay(k,r)) for r in raw.values()])
    out[policy]=dict(valid_neighbors=count,patterns=patterns,opposite_example=pair)
    print(policy,count,patterns,pair['slots'] if pair else None)
out['hashes']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [HERE/'audit.json',HERE/'repair.json',HERE/'search.py',HERE/'search.cpp',HERE/'neighbor.py']}
(HERE/'neighbor.json').write_text(json.dumps(out,indent=2))

