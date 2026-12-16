"""Exact single-eye root domains for all projected geometries in the one-trigger bijection."""
from collections import Counter
from pathlib import Path
import hashlib,json
from functools import lru_cache
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
here=Path(__file__).resolve().parent;src=here.parent/'data/corpus.json'
source=here/'triple_rule_geometry.json';sample=here/'triple_rule_control.json'
rows=json.loads(src.read_bytes())['full'];ALL=(1<<83)-1
def domain(text,c,h,edges):
    v=ALL
    for out in reversed(text):
        v=(v>>1)|((v&1)<<82)
        if c==out:v&=h
        else:
            extra=0
            for a,b,bit in edges:
                if v>>a&1 or v>>b&1:extra|=bit
            v|=extra
        if not v:break
    return v
def check(h,edges):
    domains=[]
    for c in [60]+[i for i in range(83) if i!=60]:
        acc=ALL
        for name,row in rows.items():
            acc&=domain(row,c,h,edges)
            if not acc:return dict(failure=c,panel=name)
        domains.append(acc)
    ok=np.array([[bool(m>>i&1) for i in range(83)] for m in domains])
    m=maximum_bipartite_matching(csr_matrix(ok),perm_type='column')
    return dict(failure=None if min(m)>=0 else 'matching')
def main():
    source_data=json.loads(source.read_bytes())
    gs=sorted(set(tuple(r[:5]) for r in source_data['geometries']))
    res=[]
    for mid,a,b,c,d in gs:
        h=int(source_data['masks'][mid][2])
        edges=[(x,y,(1<<x)|(1<<y)) for x,y in ((a,b),(c,d))]
        res.append(dict(geometry=[mid,a,b,c,d],**check(h,edges)))
    print(len(gs),Counter(r['failure'] for r in res),flush=True)
    (here/'triple_rule_geometry_screen.json').write_text(json.dumps(dict(results=res,coords='full raw0 shared reset; q outside exchange support makes the single-eye projection independent of the actual trigger head',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,source,Path(__file__))})))
if __name__=='__main__':main()
