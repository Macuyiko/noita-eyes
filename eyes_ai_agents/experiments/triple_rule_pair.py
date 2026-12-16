"""Pair root restrictions on the residual late-compatible geometries."""
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import ctypes,hashlib,json,tempfile,random,itertools
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
from triple_rule_geometry_screen import here,source,src,rows
prior=here/'triple_rule_geometry_screen.json'
geo=json.loads(source.read_bytes())
native=Path(tempfile.gettempdir())/'triple_rule_pair1451.dll'
fn=ctypes.CDLL(str(native)).paircheck
I=np.ctypeslib.ndpointer(dtype=np.int32,ndim=1,flags='C_CONTIGUOUS')
B=np.ctypeslib.ndpointer(dtype=np.uint8,ndim=1,flags='C_CONTIGUOUS')
fn.argtypes=[I,I,ctypes.c_int,B]+[ctypes.c_int]*7+[np.ctypeslib.ndpointer(dtype=np.uint8,ndim=2,flags='C_CONTIGUOUS')]
fn.restype=None
def calc(g,streams,plant=None):
    mid,a,b,c,d,q=g;mask=int(geo['masks'][mid][2])
    allowed=np.array([mask>>i&1 for i in range(83)],np.uint8)
    text=np.array(sum(streams,[]),np.int32);ls=np.array(list(map(len,streams)),np.int32)
    def pair(x,y):
        out=np.empty((83,83),np.uint8)
        fn(text,ls,len(ls),allowed,q,a,b,c,d,x,y,out)
        if plant is not None:assert out[plant.index(x),plant.index(y)]
        return out
    kept=[]
    for x in (60,2,37,29,13,25,66):
        others=[y for y in range(83) if y!=x]
        tabs=np.array([pair(x,y) for y in others])
        choices=[]
        for i in range(83):
            z=tabs[:,i]
            if z.any(axis=1).all() and np.all(maximum_bipartite_matching(csr_matrix(z),perm_type='column')>=0):choices.append(i)
        if plant is not None:assert plant.index(x) in choices
        kept.append([x,choices])
        if not choices:break
    return dict(geometry=g,roots=kept,passed=bool(kept[-1][1]))
def main():
    passing={tuple(r['geometry']) for r in json.loads(prior.read_bytes())['results'] if r['failure'] is None}
    gs=[g for g in geo['geometries'] if tuple(g[:5]) in passing]
    g=gs[0];mid,a,b,c,d,q=g;h=int(geo['masks'][mid][2]);opts=[i for i in range(83) if h>>i&1]
    rng=random.Random(1451);root=rng.sample(range(83),83);plant=[]
    for raw in rows.values():
        deck=root.copy();ct=[]
        for _ in raw:
            head=rng.choice(opts);ct.append(deck[head])
            if head==q:deck[a],deck[b]=deck[b],deck[a];deck[c],deck[d]=deck[d],deck[c]
            deck=deck[-1:]+deck[:-1]
        plant.append(ct)
    calc(g,plant,root)
    with ThreadPoolExecutor(max_workers=8) as pool:res=list(pool.map(lambda key:calc(key,list(rows.values())),gs))
    print(len(gs),sum(r['passed'] for r in res),Counter(r['roots'][-1][0] for r in res if not r['passed']))
    (here/'triple_rule_pair.json').write_text(json.dumps(dict(results=res,coords='full raw0; residue of late 45-cell schedule, contiguous-pair read masks and common reset; full-length synthetic key retained',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,source,prior,Path(__file__),here/'triple_rule_pair.c',native)})))
if __name__=='__main__':main()
