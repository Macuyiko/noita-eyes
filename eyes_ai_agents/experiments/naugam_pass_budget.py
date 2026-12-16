"""Compare full-panel root domains with and without a repeated-overtaker budget."""
import ctypes,hashlib,json,random,tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
prior=here/'naugam_root_cost_scan.json'
rows=json.loads(src.read_bytes())['full']
native=Path(tempfile.gettempdir())/'naugam_pass_budget1448.dll'
fn=ctypes.CDLL(str(native)).roots
fn.argtypes=[np.ctypeslib.ndpointer(dtype=np.int32,ndim=1,flags='C_CONTIGUOUS')]+[ctypes.c_int]*6+[np.ctypeslib.ndpointer(dtype=np.uint8,ndim=2,flags='C_CONTIGUOUS')]
fn.restype=None
def domain(row,d,s,k,w,offset=0):
    out=np.empty((83,83),np.uint8)
    fn(np.array(row,np.int32),len(row),d,s,k,w,offset,out)
    return out
def get(row,d,s,k):
    return np.bitwise_and.reduce([domain(row,d,s,k,w,i) for w,i in [(16,0),(16,8),(24,0),(24,12)]])
def matching(mask):
    return bool(np.all(maximum_bipartite_matching(csr_matrix(mask),perm_type='column')>=0))
def test(pair):
    d,s=pair
    raw=np.ones((83,83),np.uint8);tight=raw.copy();isolated=[]
    for n,r in rows.items():
        old=domain(r,d,s,37,1)
        mask=get(r,d,s,37)
        assert np.all(mask<=old)
        raw&=old;tight&=mask
        if not matching(mask):isolated.append(n)
    return dict(d=d,s=s,base=int(raw.sum()),strong=int(tight.sum()),oldpass=matching(raw),
                passed=matching(tight),isolated=isolated,empty=np.where(~tight.any(axis=1))[0].tolist())
def plant():
    rng=random.Random(1448)
    for d,s in [(8,35),(30,11),(33,8),(7,31)]:
        root=rng.sample(range(83),83)
        for n,r in rows.items():
            deck=root.copy();ct=[]
            for _ in r:
                i=rng.randrange(37);c=deck[i];ct.append(c)
                j=(i+d)%83;deck[i],deck[j]=deck[j],deck[i];deck=deck[-s:]+deck[:-s]
            mask=get(ct,d,s,37)
            assert all(mask[c,i] for i,c in enumerate(root))
def main():
    plant()
    pairs=json.loads(prior.read_bytes())['pairs']
    with ThreadPoolExecutor(max_workers=8) as pool:res=list(pool.map(test,pairs))
    new=[r for r in res if r['oldpass'] and not r['passed']]
    print('new',new,'reduced',sum(r['strong']<r['base'] for r in res),'removed',sum(r['base']-r['strong'] for r in res))
    (here/'naugam_pass_budget.json').write_text(json.dumps(dict(results=res,coords='all nine raw0 common reset contiguous K37; four block partitions intersected; 4 full synthetic sources',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prior,native,here/'naugam_pass_budget.c',Path(__file__))})))
if __name__=='__main__':main()
