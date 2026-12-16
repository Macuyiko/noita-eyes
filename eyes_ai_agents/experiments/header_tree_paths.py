"""Common binary post-header states. Backward propagation over shared body prefixes."""
from pathlib import Path
import hashlib,random,json
from functools import lru_cache
from three_cycle_saturated import expand
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
N=(1<<83)-1
def matching(ds):
    owner={}
    def aug(c,seen):
        bits=ds[c]
        while bits:
            b=bits&-bits;bits-=b
            if b in seen:continue
            seen.add(b)
            if b not in owner or aug(owner[b],seen):
                owner[b]=c;return True
        return False
    return all(aug(c,set()) for c in sorted(range(83),key=lambda c:ds[c].bit_count()))
def scan(rows,g,H,pin=None):
    a,b=expand(*g);end=[i for i in range(83) if a[i]!=b[i]]
    lin=N^sum(1<<j for j in end)
    e=[(1<<i,1<<a[i],1<<b[i]) for i in end]
    def back(x,flag=2):
        v=x>>1&lin
        for bit,d,f in e:
            if (flag!=1 and x&d) or (flag!=0 and x&f):v|=bit
        return v
    def step(v,c):
        if v==N:return base[c]
        return tuple(back(x&~H)&H if i==c else N if x==N else back(x) for i,x in enumerate(v))
    base=[tuple(back(N^H)&H if i==j else N for i in range(83)) for j in range(83)]
    allv=(N,)*83
    @lru_cache(None)
    def walk(t,subset):
        children={}
        for i in subset:
            if t<len(rows[i]):children.setdefault(rows[i][t],[]).append(i)
        if not children:return allv
        out=None
        for c,group in children.items():
            ds=step(walk(t+1,tuple(group)),c)
            out=ds if out is None else tuple(x&y for x,y in zip(out,ds))
        return out
    live=[];initial=0;union=[0]*83
    for bits in range(512):
        if len(set((row[0],bits>>i&1) for i,row in enumerate(rows)))!=len(set(row[0] for row in rows)):continue
        ds=[N]*83
        for k in (0,1):
            ids=tuple(i for i in range(9) if bits>>i&1==k)
            if not ids:continue
            hits={rows[i][0] for i in ids}
            for c,x in enumerate(walk(1,ids)):
                ds[c]&=back(x&~H,k)&H if c in hits else back(x,k)
        if not all(ds):continue
        initial+=1
        if not matching(ds):continue
        live.append(bits)
        union=[x|y for x,y in zip(union,ds)]
        if pin and bits==pin[0]:assert all(ds[c]>>j&1 for j,c in enumerate(pin[1]))
    if pin:assert pin[0] in live
    return dict(initial=initial,live=live,domain=sum(x.bit_count() for x in union))
if __name__=='__main__':
    rows=list(json.loads(C.read_bytes())['full'].values())
    old=P.with_name('three41hard.jsonl')
    cases=[x for x in map(json.loads,old.read_text().splitlines()) if x[0]==0]
    jobs=[x for x in cases if x[4]=='None'][:11]+[x for x in cases if x[4]=='False'][:11]
    rng=random.Random(2127);out=[]
    for j,(idx,g,H,tag,st,n) in enumerate(jobs):
        r=scan(rows,g,H)
        print(j,st,r['initial'],len(r['live']),r['domain'],flush=True)
        a,b=expand(*g)
        heads=[i for i in range(83) if H>>i&1]
        flags=[rng.choice([k for k,m in enumerate((a,b)) if m[x] not in heads]) if x in heads else 0 for x in range(83)]
        root=rng.sample(range(83),83)
        fake=[];bits=0;trie={}
        for i,row in enumerate(rows):
            d=root[:];z=[];key=()
            for t,c in enumerate(row):
                key=key+(c,)
                x=trie.setdefault(key,rng.choice(heads))
                if not t:
                    bits|=flags[x]<<i
                    key=(flags[x],)
                z.append(d[x]);prev=d[:]
                for u,v in enumerate((a,b)[flags[x]]):d[v]=prev[u]
            fake.append(z)
        plant=scan(fake,g,H,(bits,root))
        out.append(dict(record=jobs[j],result=r,key=hashlib.sha256(bytes(root+flags+heads)).hexdigest(),true_bits=bits,plant=plant))
    P.with_suffix('.json').write_text(json.dumps(dict(seed=2127,records=out,frame='raw0, all 1036, zero based header inclusive, exposed',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (C,P,P.with_name('seeded_row_pair_classes.py'))})))
