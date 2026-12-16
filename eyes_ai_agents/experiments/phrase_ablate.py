from phrase_fold import *
import collections,subprocess,math
from phrase_predict import test,flattened
Q=Path(__file__)
W=words();ct=flattened(D,W)
def make(mode):
    p={u:u for u in ct}
    def root(x):
        while p[x]!=x:x=p[x]
        return x
    def tie(a,b):p[root(a)]=root(b)
    g=collections.defaultdict(list)
    for k,w in W.items():
        for i,x in enumerate(w,1):
            if i<=24:tie((k,i),('W1',i))
            if mode=='core':
                for j in range(i+1,len(w)+1):
                    if ct[k,i]==ct[k,j]:g[w[i-1:j]].append((k,i))
            elif mode!='split' or not (i==25 and k in ('W1','E2') or k=='W1' and 25<i<29 or k=='E2' and 25<i<34):
                g[x,].append((k,i))
    for segment,l in g.items():
        a,b=l[0]
        for k,i in l[1:]:
            for t in range(len(segment)):tie((k,i+t),(a,b+t))
    ids={}
    return {k:tuple(ids.setdefault(root((k,i)),len(ids)) for i in range(1,len(w)+1)) for k,w in W.items()}
def run(w,rows,limit,ms=None):
    s=[str(limit)]
    for k,r in w.items():s.append(str(len(r))+' '+' '.join(f'{h} {c}'for h,c in zip(r,rows[k])))
    if ms:s.extend(' '.join(map(str,list(m)+[-1]*(4-len(m))))for m in ms)
    out=subprocess.check_output([Q.parents[1]/'tmp/phrase_ablate.exe'],input=('\n'.join(s)+'\n').encode()).decode().splitlines()
    n=max(map(max,w.values()))-23
    assert int(out[0])==(len(ms) if ms else sum(math.comb(n,i)for i in range(limit+1)))
    return int(out[0]),[tuple(x for x in map(int,r.split())if x>=0)for r in out[1:]]
def ref(w,rows,m):
    a=[int(h in m)for h in range(max(map(max,w.values()))+1)]
    o=fold(w,rows,classes=a)
    if o['collision']:return False
    H={}
    for h,v in o['labels'].items():
        if H.setdefault(v,a[h])!=a[h]:return False
    return all(o['positions'][k,i+1][c] not in H for k,row in rows.items()for i,c in enumerate(row[:-1]))
if __name__=='__main__':
    rows={k:D[k][1:]for k in W}
    rng=random.Random(2219);results={}
    F=Q.with_name('phrase_predict.json')
    forced=json.loads(F.read_text())['results'][1]['pred']
    for mode in ['full','split','core']:
        w=make(mode);c=collections.Counter(itertools.chain(*w.values()))
        print(mode,len(c),len(ct)-len(c),flush=True)
        a=test(w,ct,83)
        assert a['pred']==forced and len(forced)==141
        ms=[tuple(sorted(rng.sample(range(24,len(c)),i%4)))for i in range(16)]
        for m in ms:
            heads=[2*rng.randrange(18)+int(h in m)for h in c]
            moves=[]
            for b in range(2):
                z=rng.sample(range(36,83),47);rest=list(range(36))+z[36:];rng.shuffle(rest)
                moves.append(z[:36]+rest)
            r={}
            for k,tape in w.items():
                state=list(range(83));r[k]=[]
                for h in tape:
                    r[k].append(state[heads[h]]);state=[state[i]for i in moves[int(h in m)]]
            assert run(w,r,-1,[m])[1]==[m]
        n,sol=run(w,rows,3)
        check=ms+rng.sample(sol,min(12,len(sol)))
        assert run(w,rows,-1,check)[1]==[m for m in check if ref(w,rows,m)]
        freq=collections.Counter((len(m),sum(c[h]for h in m)) for m in sol)
        same=sum((w['E1'][49] in m)==(w['W1'][49] in m)for m in sol)
        print(n,len(sol),freq,same,flush=True)
        results[mode]=dict(words=w,forced=a['pred'],tested=n,survivors=sol,same50=same)
    Q.with_suffix('.json').write_text(json.dumps(dict(sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest()for p in (C,Q,P,F,Q.with_suffix('.cpp'),Q.with_name('phrase_predict.py'))},raw='zero based [1,end) W1 E2 E1',results=results)))
