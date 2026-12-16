"""Move among exact full-panel fits, then balance and invert the input transitions."""
import hashlib,json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from numba import njit
from rare_state_fragments import catalogue,replay
from rare_state_regularize import complete,audit
from rare_state_exceptions import HERE,ROOT


@njit(nogil=True)
def evaluate(fs,key,root,panels):
    k=fs.shape[1];edges=np.zeros((k,83),np.uint8);ends=np.zeros((k,83),np.uint8)
    incoming=np.zeros(k,np.int64);out=np.zeros(k,np.int64)
    for row in panels:
        s=root
        for c in row:
            if c<0:break
            t=fs[key[c],s]
            if t<0:return 10000.
            if not edges[s,c]:
                edges[s,c]=1;ends[t,c]=1;incoming[t]+=1;out[s]+=1
            s=t
    largest=max(np.max(incoming),np.max(out))
    least=83-max(np.sum(ends,axis=1))
    return largest*1.+max(0,largest+1-least)*2.+np.sum(incoming)*.24+np.sum(incoming*incoming+out*out)*.0008


@njit(nogil=True)
def improve(fs,key,root,panels,seed):
    np.random.seed(seed)
    curr=evaluate(fs,key,root,panels);best=curr;kept=key.copy()
    for t in range(65000):
        c=np.random.randint(83);old=key[c]
        key[c]=np.random.randint(len(fs))
        score=evaluate(fs,key,root,panels)
        temp=.25+1.1*((t//800)%3)
        if score<=curr or np.random.random()<np.exp((curr-score)/temp):
            curr=score
            if score<best:best=score;kept=key.copy()
        else:key[c]=old
        if t%5000==4999:key=kept.copy();curr=best
    return kept


def task(args):
    i,rr,rows,packed,maps,fs=args
    key=improve(fs,np.array(rr['chart']),rr['replay']['root'],packed,143700+i)
    w=replay(rows,[maps[x] for x in key])
    assert w
    regular=complete(w)
    return dict(index=i,table=w,regular=regular,inputs=audit(regular,rows) if regular else None)


def main():
    p=HERE/'rare_state_root_fit.json';src=ROOT/'data/corpus.json'
    rows=list(json.loads(src.read_bytes())['full'].values())
    assert sum(map(len,rows))==1036
    packed=np.full((9,max(map(len,rows))),-1)
    for i,row in enumerate(rows):packed[i,:len(row)]=row
    maps,_=catalogue(6);fs=np.array(maps)
    jobs=[(i,r,rows,packed,maps,fs) for i,r in enumerate(json.loads(p.read_bytes())['results']['target6']) if r['replay']]
    with ThreadPoolExecutor(max_workers=10) as pool:results=list(pool.map(task,jobs))
    good=[r for r in results if r['regular']]
    print('regular full keys',len(good),[(r['index'],r['regular']['k'],len(r['table']['exceptions'])) for r in good],flush=True)
    paths=[src,p,HERE/'rare_state_regularize.py',HERE/'rare_state_balance.py']
    (HERE/'rare_state_balance.json').write_text(json.dumps(dict(results=results,coords='raw0 all full common entry; all fitted retrospectively',
      hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
