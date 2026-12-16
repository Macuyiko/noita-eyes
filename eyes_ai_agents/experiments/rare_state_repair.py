"""Constraint-directed chart repair on fragments, with direct physical verification."""
from rare_state_fragments import *

@njit(nogil=True)
def repair(words,aff,key,image,k,seed,steps):
    np.random.seed(seed)
    n=len(words);allbits=(1<<k)-1
    fail=np.zeros(n,np.int8);weights=np.ones(n,np.int64)
    for i in range(n):
        mask=allbits
        for v in words[i]:mask=image[key[v],mask]
        fail[i]=mask==0
    cost=np.sum(fail);best=cost;saved=key.copy()
    tabu=np.zeros(83,np.int32)
    for t in range(1,steps+1):
        if cost==0:break
        bad=np.flatnonzero(fail)
        i=bad[np.random.randint(len(bad))]
        pick=-1;new=-1;low=1e9
        for c in words[i]:
            old=key[c]
            for it in range(32):
                z=np.random.randint(k) if it<4 else np.random.randint(len(image))
                if old==z:continue
                key[c]=z
                mask=allbits
                for v in words[i]:mask=image[key[v],mask]
                if mask:
                    diff=0
                    for j in aff[c]:
                        if j<0:break
                        mask=allbits
                        for v in words[j]:mask=image[key[v],mask]
                        diff+=(int(mask==0)-fail[j])*weights[j]
                    score=diff+np.random.random()*1.8+2*int(tabu[c]>t)
                    if score<low:low=score;pick=c;new=z
                key[c]=old
        if pick<0:
            weights[i]+=1
            continue
        if low>=1.:
            for j in bad:weights[j]+=1
        if t%600==0:weights=(weights+1)//2
        key[pick]=new;tabu[pick]=t+4
        for j in aff[pick]:
            if j<0:break
            mask=allbits
            for v in words[j]:mask=image[key[v],mask]
            cost-=fail[j];fail[j]=int(mask==0);cost+=fail[j]
        if cost<best:best=cost;saved=key.copy()
    return best,saved


def task(job):
    seed,k,rows,maps,im,data,key,steps=job
    scores=[]
    for words,idx,_ in data[1:]:
        cost,key=repair(words,idx,np.array(key),im,k,seed,steps)
        scores.append(int(cost))
        if cost:break
    w=replay(rows,[maps[i] for i in key])
    return dict(scores=scores,replay=w,complete=full_encoder(w) if w else None,chart=key.tolist())


def main():
    src=ROOT/'data/corpus.json';ps=HERE/'five_state_raw/covered_inputs.json'
    data=json.loads(src.read_bytes());prior=HERE/'rare_state_fragments.json'
    res=json.loads(prior.read_bytes())['results']
    plant=json.loads(ps.read_bytes())['source0']['full']
    out={}
    for tag,k,raw in [('plant',5,plant),('target',6,data['full'])]:
        rows=[raw[p] for p in data['names']];assert sum(map(len,rows))==1036
        maps,im=catalogue(k);stages=build(rows)
        jobs=[(143550+i,k,rows,maps,im,stages,r['chart'],30000) for i,r in enumerate(res[tag])]
        with ThreadPoolExecutor(max_workers=10) as pool:r=list(pool.map(task,jobs))
        out[tag]=r
        print(tag,[x['scores'] for x in r],flush=True)
    paths=[src,ps,prior,HERE/'rare_state_fragments.py',HERE/'rare_state_repair.py']
    (HERE/'rare_state_repair.json').write_text(json.dumps(dict(results=out,coords='full raw0 retrospective, separate start per fragment',
      hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
