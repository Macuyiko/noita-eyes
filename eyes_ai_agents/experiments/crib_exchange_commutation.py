"""Commuting movements on the space bank, independent of geometry, labelling and exchange schedule."""
from collections import defaultdict
from itertools import combinations
import hashlib
import json
from pathlib import Path
import random

import numpy as np
from sympy import Matrix,floor
from sympy.matrices.normalforms import hermite_normal_form
from crib_exchange_residence import propagate,residence_chart,QUOTE

HERE=Path(__file__).resolve().parent


def collision(obs,lifes,abc):
    adj=defaultdict(list)
    for u,a,v in obs:
        adj[u].append((a,v));adj[a].append((u,-v))
    visited=set()
    for root in adj:
        if root in visited:continue
        pos={root:np.zeros(len(abc),dtype=int)};stack=[root];cycles=set()
        while stack:
            x=stack.pop()
            for y,d in adj[x]:
                z=pos[x]+d
                if y not in pos:pos[y]=z;stack.append(y)
                elif np.any(z!=pos[y]):cycles.add(tuple(int(i) for i in z-pos[y]))
        visited.update(pos)
        if cycles:
            H=hermite_normal_form(Matrix(sorted(cycles)).T)
            piv=list(H.T.rref()[1]);inv=H[piv,:].inv()
            def reduce(v):
                b=Matrix(v);frac=inv*b[piv,:]
                return tuple(map(int,b-H*frac.applyfunc(floor)))
        else:
            def reduce(v):return tuple(v)
        reps=defaultdict(list)
        for node,vec in pos.items():reps[reduce(vec)].append(node)
        for group in reps.values():
            for a,b in combinations(group,2):
                if isinstance(a,str) and isinstance(b,str) and '<swap>' not in (a,b):
                    return dict(heads=[a,b])
                if isinstance(a,tuple) and isinstance(b,tuple):
                    overlap=sorted(set(lifes[a])&set(lifes[b]))
                    if overlap:return dict(cards=[a,b],overlapping_segments=overlap)
    return None


def main():
    source=HERE.parent/'data/corpus.json';data=json.loads(source.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    row=data['E3'];txt=QUOTE.replace('\n',' ').replace('us the reveal','us to reveal')[6:6+len(row)]
    states,_,segs,_=propagate(txt,row,42,83)
    obs,life,abc,_=residence_chart(txt,row,states,segs,1)
    fail=collision(obs,life,abc)
    print(fail,flush=True)
    minimal=None
    if fail:
        subset=list(range(len(obs)))
        for j in subset.copy():
            trial=[i for i in subset if i!=j]
            if collision([obs[i] for i in trial],life,abc):subset=trial
        minimal=dict(equations=[dict(residence=obs[i][0],head=obs[i][1],prefix=obs[i][2].tolist()) for i in subset],
                     collision=collision([obs[i] for i in subset],life,abc))
        print(len(subset),minimal['collision'])
    # Physical commuting bank: independent rotations on two 21-slot rings; the
    # other bank has independent unconstrained permutations for each letter.
    rng=random.Random(1627);controls=[]
    for _ in range(12):
        heads=dict(zip(sorted(set(txt)),rng.sample(range(83),len(set(txt)))))
        if heads[' ']>=42:
            h=heads[' '];heads={a:(0 if x==h else h if x==0 else x) for a,x in heads.items()}
        h=heads[' '];q=rng.randrange(42,83)
        moves={}
        for a in heads:
            dx,dy=rng.randrange(21),rng.randrange(21)
            moves[a]=[(i+dx)%21 for i in range(21)]+[21+(i+dy)%21 for i in range(21)]+rng.sample(range(42,83),41)
        p=list(range(83));p[h],p[q]=q,h;moves[' ']=p
        root=rng.sample(range(83),83);deck=root.copy();ct=[]
        for a in txt:ct.append(deck[heads[a]]);deck=[deck[x] for x in moves[a]]
        state,_,segments,_=propagate(txt,ct,42,83)
        trace,ls,letters,_=residence_chart(txt,ct,state,segments,1)
        assert collision(trace,ls,letters) is None
        controls.append(hashlib.sha256(json.dumps([root,heads,moves]).encode()).hexdigest())
    files=[source,Path(__file__),HERE/'crib_exchange_residence.py',HERE/'naugam_transcribing_scan.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(collision=fail,minimal=minimal,controls=controls,raw='E3[0:137) edited source offset6',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()

