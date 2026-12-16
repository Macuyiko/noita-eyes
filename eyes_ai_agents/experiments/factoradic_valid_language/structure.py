"""No corpus or plant input: fixed permutation law and valid-key initializer."""
import importlib.util
import itertools
from pathlib import Path
import random
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('n102_matching',ROOT/'experiments/factoradic_matching/matching.py');M=importlib.util.module_from_spec(spec);spec.loader.exec_module(M)
P=list(itertools.permutations(range(6)))[:120];RANK={p:i for i,p in enumerate(P)}
def compose(a,b):return tuple(a[j] for j in b)
MUL=[[RANK[compose(a,b)] for b in P] for a in P];INV=[RANK[tuple(p.index(j) for j in range(6))] for p in P]
COS=sorted({tuple(sorted((i,MUL[80][i]))) for i in range(120)});CLASS={v:c for c,pair in enumerate(COS) for v in pair}
ALL=(1<<83)-1;MASKS=[sum(1<<g for g in range(83) if any(x and MUL[g][x]<83 for x in pair)) for pair in COS]
LOW=np.array([v&((1<<64)-1) for v in MASKS],dtype=np.uint64);HIGH=np.array([v>>64 for v in MASKS],dtype=np.uint64)
UNIVERSAL=[c for c,v in enumerate(MASKS) if v==ALL]
def initial(size,p,seed):
    assert 3<=size<=31;rng=random.Random(int(seed));vertices=[c for c in range(60) if c not in UNIVERSAL];rng.shuffle(vertices)
    adj=[[j for j,b in enumerate(vertices) if i!=j and MASKS[a]|MASKS[b]==ALL] for i,a in enumerate(vertices)];matching=M.maximum_matching(adj);assert len(matching)==28
    pairs=[[vertices[a],vertices[b]] for a,b in matching];universals=list(UNIVERSAL);rng.shuffle(universals);groups=[[c] for c in universals]+pairs[:size-3];colors=list(range(size));rng.shuffle(colors);mapping=[-1]*60
    for color,pool in zip(colors,groups):
        for c in pool:mapping[c]=color
    for c in range(60):
        if mapping[c]<0:mapping[c]=rng.choices(range(size),weights=p,k=1)[0]
    assert all(sum(1 for c,v in enumerate(mapping) if v==char)>0 for char in range(size))
    assert all(__import__('functools').reduce(int.__or__,(MASKS[c] for c,v in enumerate(mapping) if v==char),0)==ALL for char in range(size))
    return np.array(mapping,dtype=np.int64)
