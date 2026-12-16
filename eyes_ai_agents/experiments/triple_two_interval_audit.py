"""Verify the two-interval key in physical coordinates, then test free reset decks."""
from pathlib import Path
import json,hashlib
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json';source=here/'triple_two_interval_key.json'
rows=json.loads(src.read_bytes())['full'];artifact=json.loads(source.read_bytes());key=artifact['key']
s=artifact['first']['stride'];allowed={i*s%83 for i in key['allowed']}
q,=[i*s%83 for i in key['B_heads']]
swap={int(a)*s%83:b*s%83 for a,b in key['swap_map'].items()}
def physical(deck,word):
    w=[]
    for h in word:
        assert h in allowed
        w.append(deck[h])
        if h==q:
            for a,b in swap.items():
                if a<b:deck[a],deck[b]=deck[b],deck[a]
        deck=deck[-s:]+deck[:-s]
    return w
begins=list(zip(('E4','W4','E5'),(57,59,58),(102,105,103)))
roots=[]
for idx,(n,a,b) in enumerate(begins):
    deck=[0]*83
    for j,c in enumerate(key['roots'][idx]):deck[j*s%83]=c
    roots.append(deck)
    assert physical(deck.copy(),[s*i%83 for i in key['heads'][idx]])==rows[n][a:b]
for h in allowed:assert ((swap.get(h,h) if h==q else h)+s)%83 not in allowed
normal=np.array([(p+s)%83 for p in range(83)])
rare=np.array([(swap.get(p,p)+s)%83 for p in range(83)])
canread=np.array([p in allowed for p in range(83)]);trigger=np.arange(83)==q
def domains(row):
    future=np.ones((83,83),bool)
    for c in reversed(row):
        ordinary=future[:,normal];special=future[:,rare]
        prev=ordinary | (special & ~trigger)
        prev[c]=canread & np.where(trigger,special[c],ordinary[c])
        future=prev
    return future
def ok(row):
    return all(maximum_bipartite_matching(csr_matrix(domains(row)),perm_type='column')>=0)
for idx,(n,a,b) in enumerate(begins):
    dm=domains(rows[n][a:b]);assert all(dm[c,p] for p,c in enumerate(roots[idx]))
out={}
for n,row in rows.items():
    if ok(row):continue
    lo=1;hi=len(row)
    while lo<hi:
        mid=(lo+hi)//2
        if any(not ok(row[a:a+mid]) for a in range(len(row)-mid+1)):hi=mid
        else:lo=mid+1
    for a in range(len(row)-lo+1):
        dm=domains(row[a:a+lo])
        if not all(maximum_bipartite_matching(csr_matrix(dm),perm_type='column')>=0):
            out[n]=dict(start=a,end=a+lo,empty=np.flatnonzero(~dm.any(axis=1)).tolist());break
print(out)
(here/'triple_two_interval_audit.json').write_text(json.dumps(dict(failures=out,roots=roots,allowed=sorted(allowed),trigger=q,swap=swap,cut=s,
    coords='all nine full raw0 searched; shortest failing segment per panel under arbitrary private entry and unconstrained plaintext',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,source,Path(__file__))})))
