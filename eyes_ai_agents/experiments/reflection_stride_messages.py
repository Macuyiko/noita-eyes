"""Approximate sum-product proposal for a known-stride synthetic instance. Always verify by replay."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import hashlib,json,subprocess
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
base=Path(__file__).resolve().parents[1]
js="const f=require('./experiments/reflection_stride.cjs');console.log(JSON.stringify({rows:f.plant,heads:f.heads,pt:f.pt,root:f.root}))"
data=json.loads(subprocess.check_output(['node','-e',js],cwd=base))
rows=[np.array(r) for r in data['rows'][:8]]
heads=data['heads']; cards=np.concatenate(rows); n=len(cards); ranks=np.arange(83)
mask=np.array([np.isin((sign*(ranks[None,:]-ranks[:,None]))%83,heads).astype(float) for sign in [1,-1]])
parity=np.concatenate([np.arange(len(r))%2 for r in rows])
even=parity==0
def replay(deck,row,m,stride):
    d=np.roll(deck,-stride*m)
    result=[]
    for c in row:
        h=int(np.flatnonzero(d==c)[0])
        if h!=0 and h not in heads:return None
        result.append(h)
        d=d[(int(h==0)-ranks)%83]
    return result
def attempt(stride):
    messages=np.zeros((n,83));bias=np.zeros(83);reports=[]
    for it in range(12):
        logs=np.zeros((83,83))
        np.add.at(logs,cards,messages)
        # Column scaling approximates the one-card-per-position constraint.
        for _ in range(15):
            v=logs+bias
            probs=np.exp(v-v.max(axis=1,keepdims=True));probs/=probs.sum(axis=1,keepdims=True)
            bias-=0.5*np.log(np.maximum(1e-12,probs.sum(axis=0)))
            bias-=bias.mean()
        _,slots=linear_sum_assignment(-logs)
        deck=np.argsort(slots)
        possible=all(replay(deck,r,m,stride) is not None for m,r in enumerate(rows))
        if it%10==0 or possible:reports.append([it,int(sum(deck==data['root'])),possible])
        if possible:break
        v=logs[cards]+bias-messages
        cavity=np.exp(v-v.max(axis=1,keepdims=True))
        cavity/=cavity.sum(axis=1,keepdims=True)
        # This prior is disclosed to the heuristic, and matches the plant generator.
        weight=(6/7)/41
        ordlike=np.empty_like(cavity)
        for p in (0,1):
            sel=parity==p;ordlike[sel]=weight*(cavity[sel]@mask[p].T)
        sep=cavity/7
        a=np.zeros_like(cavity);b=np.zeros_like(cavity);bsep=np.empty_like(cavity)
        off=0
        for m,row in enumerate(rows):
            a[off,(m*stride)%83]=1
            end=off+len(row)
            for t in range(off,end-1):
                step=1 if even[t] else -1
                v=a[t]*ordlike[t]+np.roll(a[t]*sep[t],step)
                a[t+1]=v/max(v.sum(),1e-300)
            tail=np.ones(83)
            for t in range(end-1,off-1,-1):
                b[t]=tail
                shifted=np.roll(tail,-1 if even[t] else 1);bsep[t]=shifted
                v=tail*ordlike[t]+shifted*sep[t]
                tail=v/max(v.max(),1e-300)
            off=end
        proposal=a*bsep/7
        for p in (0,1):
            sel=parity==p;proposal[sel]+=weight*((a[sel]*b[sel])@mask[p])
        proposal=np.log(np.maximum(1e-24,proposal))
        proposal-=proposal.max(axis=1,keepdims=True)
        messages=0.8*messages+0.2*proposal
    res=replay(deck,data['rows'][8],8,stride)
    out={'codeSHA256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'plantHash':hashlib.sha256(json.dumps(data,separators=(',',':')).encode()).hexdigest(),'stride':stride,'knownSeparatorRate':'1/7','iterations':it+1,'trainingReplay':possible,'correctRoot':int(sum(deck==data['root'])),'exactReserve':res==data['pt'][8],'trace':reports}
    return out

if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=8) as pool:
        results=list(pool.map(attempt,range(83)))
    fits=[r for r in results if r['trainingReplay']]
    print([(r['stride'],r['correctRoot'],r['exactReserve']) for r in fits])
    (base/'experiments/reflection_stride_messages.json').write_text(json.dumps(results,indent=2))
