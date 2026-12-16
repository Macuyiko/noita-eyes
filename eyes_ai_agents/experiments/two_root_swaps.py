"""Exhaust one additional root transposition using signed commuting square constraints."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random

import numpy as np
from numba import njit
from one_swap_third_panel import rename, accepts
from overlap_shared_entry_orbits import relations

HERE = Path(__file__).resolve().parent


def arrays(rows, edits, variable=0, panels=(0,1,2)):
    edges = relations(rows, edits, (0,1,2))
    # A two-edge path has each coordinate in [-2,2], so balanced base five
    # encodes its translation uniquely. Compress the sums to dense indices.
    directed=[]
    for (_,x),(_,y),d,(_,p,q) in edges:
        if p not in panels or q not in panels:continue
        p,q=int(p!=variable),int(q!=variable)
        v=sum(z*5**i for i,z in enumerate(d))
        directed.extend([(x,y,p,q,v),(y,x,q,p,-v)])
    delta=np.array([v for x,y,p,q,v in directed])
    values,lookup=np.unique(delta,return_inverse=True)
    _,sums=np.unique(values[:,None]+values,return_inverse=True)
    return np.array(directed)[:,:4],lookup,sums.reshape(len(values),len(values))


@njit
def filter_swaps(edges, steps, sums, candidates):
    keep=np.ones(len(candidates),np.bool_)
    n=len(edges)
    links=np.empty(n,np.int64)
    targets=np.empty(n,np.int64)
    ends=np.empty((83,sums.max()+1),np.int64)
    stamps=np.full(ends.shape,-1,np.int64)
    for k,(a,b) in enumerate(candidates):
        heads=np.full(83,-1,np.int64)
        for i in range(n):
            x,y,p,q=edges[i]
            if p==0:x=b if x==a else a if x==b else x
            if q==0:y=b if y==a else a if y==b else y
            links[i]=heads[x]
            heads[x]=i
            targets[i]=y
        for x in range(83):
            i=heads[x]
            while i!=-1 and keep[k]:
                j=heads[targets[i]]
                while j!=-1:
                    idx=sums[steps[i],steps[j]]
                    if stamps[x,idx]==k and ends[x,idx]!=targets[j]:
                        keep[k]=False
                        break
                    stamps[x,idx]=k
                    ends[x,idx]=targets[j]
                    j=links[j]
                i=links[i]
            if not keep[k]:break
    return keep


def scan(corrected,edits,candidates):
    mask=filter_swaps(*arrays(corrected,edits),candidates)
    out=[]
    for a,b in candidates[mask]:
        rows=[rename(corrected[0],(a,b)),*corrected[1:]]
        if accepts(rows,edits,(0,1,2)):
            out.append((int(a),int(b)))
    return int(mask.sum()),out


def control(seed):
    rng=random.Random(seed)
    template=rng.choices(range(26),k=45)
    edits=[(10,0),(39,2)]
    root=rng.sample(range(83),83)
    moves=rng.choices(range(83),k=29)
    swap=sorted(rng.sample(root,2))
    rows=[]
    for p in range(3):
        word=template.copy()
        for i,q in edits:
            if p==q:word[i]=26+p
        if p==1:word.insert(8,27)
        offset=rng.randrange(83)
        row=[]
        for h in word:
            row.append(root[(h-offset)%83])
            offset+=moves[h]
        rows.append(row if p else rename(row,swap))
    candidates=np.array([swap]+[sorted(rng.sample(root,2)) for _ in range(11)])
    count,passed=scan(rows,edits,candidates)
    expected=[tuple(s) for s in candidates if accepts([rename(rows[0],s),*rows[1:]],edits,(0,1,2))]
    assert passed==expected and tuple(swap) in passed
    return hashlib.sha256(json.dumps([root,moves,template,swap]).encode()).hexdigest()


def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'one_swap_third_panel.json'
    full=json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    rows=[full[n][a:b] for n,a,b in [('E4',57,102),('W4',59,105),('E5',58,103)]]
    controls=[control(s) for s in range(8)]
    candidates=np.array(list(combinations(range(83),2)))
    out=[]
    for case in json.loads(prior.read_bytes())['accepted']:
        swap=case['swap']
        edits=list(map(tuple,case['edits']))
        for anchor in ('W4','E5'):
            # Second swap is named in the normalized E5-label frame. Conjugation
            # by the first swap bijects transpositions, so this covers either order.
            corrected=[rename(rows[0],swap) if anchor=='W4' else rows[0],rename(rows[1],swap),rows[2]]
            count,passed=scan(corrected,edits,candidates)
            out.append(dict(first=swap,edits=edits,anchor=anchor,square=count,passed=passed))
    print(len(out)*len(candidates),sum(x['square'] for x in out),sum(len(x['passed']) for x in out))
    files=[source,prior,Path(__file__),HERE/'one_swap_third_panel.py',HERE/'overlap_shared_entry_orbits.py',HERE/'overlap_commuting_differences.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(coordinates='N1443 template offsets, normalized E5 labels',results=out,controls=controls,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':
    main()

