"""Fit positive fragments by substituting maximal legal transitions for fixed colors."""
import itertools,random,json,hashlib
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from numba import njit
from rare_state_construct import propose,full_encoder
from rare_state_exceptions import HERE,ROOT,graph


def catalogue(k):
    maps=[]
    for rank in range(1,k//2+1):
        for dest in itertools.combinations(range(k),rank):
            domain=[i for i in range(k) if i not in dest]
            for target in itertools.product(dest,repeat=len(domain)):
                if len(set(target))!=rank:continue
                f=[-1]*k
                for s,t in zip(domain,target):f[s]=t
                maps.append(f)
    image=np.zeros((len(maps),1<<k),dtype=np.uint8)
    for i,f in enumerate(maps):
        for bits in range(1<<k):
            for s,t in enumerate(f):
                if t>=0 and bits>>s&1:image[i,bits]|=1<<t
    return maps,image


@njit(nogil=True)
def optimize(words,affected,key,image,k,seed,budget):
    np.random.seed(seed)
    total=0
    losses=np.zeros(len(words),np.int16)
    for i in range(len(words)):
        mask=(1<<k)-1
        for c in words[i]:mask=image[key[c],mask]
        losses[i]=int(mask==0)
        total+=losses[i]
    best=total;saved=key.copy()
    temps=np.array([0.25,0.4,0.65,0.9])
    scratch=np.empty(affected.shape[1],np.int16)
    for t in range(budget):
        c=np.random.randint(83);old=key[c]
        new=np.random.randint(k) if np.random.randint(3)==0 else np.random.randint(len(image))
        if old==new:continue
        key[c]=new
        diff=0
        for j,i in enumerate(affected[c]):
            if i<0:break
            mask=(1<<k)-1
            for v in words[i]:mask=image[key[v],mask]
            scratch[j]=int(mask==0)
            diff+=scratch[j]-losses[i]
        temp=temps[(t//10000)%4]
        if diff<=0 or np.random.random()<np.exp(-diff/temp):
            for j,i in enumerate(affected[c]):
                if i<0:break
                losses[i]=scratch[j]
            total+=diff
            if total<best:
                best=total;saved=key.copy()
                if best==0:break
        else:key[c]=old
    return best,saved


def replay(rows,chart):
    k=len(chart[0])
    for root in range(k):
        table=[{} for _ in range(k)]
        for row in rows:
            st=root
            for c in row:
                dest=chart[c][st]
                if dest<0:break
                table[st][c]=dest;st=dest
            else:continue
            break
        else:return dict(root=root,table=table,exceptions=[c for c in range(83) if len({t[c] for t in table if c in t})>1])
    return None


def attempt(args):
    seed,k,rows,maps,image,adj,wordsets=args
    init=propose(adj,k,seed,3000)[:83].copy()
    scores=[]
    for words,affected,budget in wordsets:
        cost,init=optimize(words,affected,init.copy(),image,k,seed,budget)
        scores.append(int(cost))
        if cost:break
    chart=[maps[i] for i in init]
    witness=replay(rows,chart)
    return dict(seed=seed,scores=scores,chart=init.tolist(),replay=witness,
                complete=full_encoder(witness) if witness else None)


def build(rows):
    data=[]
    for n,budget in ((2,500000),(3,800000),(5,700000),(9,700000)):
        words=np.array(sorted({tuple(row[i:i+n]) for row in rows for i in range(len(row)-n+1)}),dtype=np.int64)
        idx=[np.flatnonzero(np.any(words==i,axis=1)) for i in range(83)]
        affected=np.full((83,max(map(len,idx))+1),-1,dtype=np.int64)
        for i,lst in enumerate(idx):affected[i,:len(lst)]=lst
        data.append((words,affected,budget))
    return data


def main():
    src=ROOT/'data/corpus.json';raw=json.loads(src.read_bytes())['full'];rows=list(raw.values())
    assert sum(map(len,rows))==1036
    ps=HERE/'five_state_raw/covered_inputs.json'
    plant=json.loads(ps.read_bytes())['source0']['full']
    if isinstance(plant,dict):plant=list(plant.values())
    results={}
    for tag,k,data in [('plant',5,plant),('target',6,rows)]:
        pairs=graph(data);adj=np.zeros((84,84),dtype=np.int32)
        for a,b in pairs:adj[a,b]=adj[b,a]=1
        maps,image=catalogue(k);wordsets=build(data)
        jobs=[(143510+i,k,data,maps,image,adj,wordsets) for i in range(12)]
        with ThreadPoolExecutor(max_workers=10) as pool:
            result=list(pool.map(attempt,jobs))
        print(tag,[r['scores'] for r in result],flush=True);results[tag]=result
    paths=[src,ps,HERE/'rare_state_exceptions.py',HERE/'rare_state_construct.py',HERE/'rare_state_fragments.py']
    (HERE/'rare_state_fragments.json').write_text(json.dumps(dict(results=results,coords='all panels raw0, retrospective, fragment fits free start; full replays require common root',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
