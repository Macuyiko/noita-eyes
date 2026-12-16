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
            if c==83:continue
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



def stage_words(rows):
    stages=[]
    for n in (2,3,5,9,16):
        words=np.array(sorted({tuple(seq[i:i+n]) for row in rows for seq in [[83]+row] for i in range(len(seq)-n+1)}),dtype=np.int64)
        ids=[np.flatnonzero(np.any(words==i,axis=1)) for i in range(84)]
        aff=np.full((84,max(map(len,ids))+1),-1,dtype=np.int64)
        for i,lst in enumerate(ids):aff[i,:len(lst)]=lst
        stages.append((words,aff))
    return stages


def rootjob(job):
    seed,k,rows,maps,image,adj,stages=job
    key=propose(adj,k,seed,3000)
    key[83]=0
    scores=[]
    for idx,(words,aff) in enumerate(stages):
        cost,key=repair(words,aff,key,image,k,seed+idx,40000)
        scores.append(int(cost))
        if cost:break
    w=replay(rows,[maps[i] for i in key[:83]])
    return dict(scores=scores,chart=key[:83].tolist(),replay=w,complete=full_encoder(w) if w else None)


def main():
    src=ROOT/'data/corpus.json';data=json.loads(src.read_bytes())
    sh=HERE/'clock_adjacent_palettes/result.json'
    shuffle=json.loads(sh.read_bytes())['cases']['euler-0-112701']['rows']
    ps=HERE/'five_state_raw/covered_inputs.json';plant=json.loads(ps.read_bytes())['source0']['full']
    results={}
    for name,k,raw,scope,count in [('plant',5,plant,9,6),('train',6,data['full'],7,12),
                                    ('target6',6,data['full'],9,36),('target5',5,data['full'],9,36),('control6',6,shuffle,9,12)]:
        full=([raw[p] for p in data['names']] if isinstance(raw,dict) else raw);rows=full[:scope];assert sum(map(len,full))==1036
        maps,image=catalogue(k);adj=np.zeros((84,84),np.int32)
        for a,b in graph(rows):adj[a,b]=adj[b,a]=1
        stages=stage_words(rows);jobs=[(143600+i,k,rows,maps,image,adj,stages) for i in range(count)]
        with ThreadPoolExecutor(max_workers=12) as pool:r=list(pool.map(rootjob,jobs))
        if scope<9:
            for rr in r:
                if not rr['replay']:continue
                root=rr['replay']['root'];chart=[maps[z] for z in rr['chart']]
                depths=[]
                for row in full[scope:]:
                    st=root
                    for t,c in enumerate(row):
                        st=chart[c][st]
                        if st<0:break
                    else:t=len(row)
                    depths.append(t)
                rr['reserve']=depths
        results[name]=r
        print(name,'replays',sum(x['replay'] is not None for x in r),'uniform',sum(x['complete'] is not None for x in r),
              'best',min([s['scores'] for s in r],key=lambda x:(-len(x),x[-1])),flush=True)
    paths=[src,sh,ps,HERE/'rare_state_root_fit.py',HERE/'rare_state_fragments.py',HERE/'rare_state_construct.py',HERE/'rare_state_exceptions.py']
    (HERE/'rare_state_root_fit.json').write_text(json.dumps(dict(results=results,coords='raw0 all nine common reset; train first seven; shuffle preserves per-panel directed bigrams and openings',
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
