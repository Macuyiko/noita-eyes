"""Seeded Naugam guard with arbitrary unknown readable positions."""
import hashlib
import json
from pathlib import Path
import numpy as np
from numba import njit

ROOT=Path(__file__).resolve().parents[1]
WEEKS=(1569024000,1602460800)
FIXED=((30,11),(33,8))


@njit
def root(seed):
    r=np.empty(426,np.int64)
    r[0]=max(seed,1)
    for i in range(1,31):r[i]=r[i-1]*16807%2147483647
    for i in range(31,34):r[i]=r[i-31]
    for i in range(34,426):r[i]=(r[i-31]+r[i-3])&0xffffffff
    deck=np.arange(83)
    for i in range(82,0,-1):
        j=(r[426-i]>>1)%(i+1)
        deck[i],deck[j]=deck[j],deck[i]
    return deck


@njit
def origins(deck,word,d):
    cards=deck.copy()
    pos=np.empty(83,np.int64)
    for i in range(83):pos[cards[i]]=i
    z=np.empty(len(word),np.int64)
    for t,c in enumerate(word):
        u=pos[c];v=(u+d)%83
        z[t]=u
        pos[c]=v;pos[cards[v]]=u
        cards[u],cards[v]=cards[v],cards[u]
    return z


@njit
def screen(z,d,s,stamps,tag):
    delta=(d+s)%83
    if not delta:return 0
    off=0
    for t,u in enumerate(z):
        h=(u+off)%83
        if stamps[(h+delta)%83]==tag or stamps[(h-delta)%83]==tag:return t
        stamps[h]=tag
        off=(off+s)%83
    return len(z)


@njit
def scan(word,start,stop,fixed):
    hits=[]
    stamps=np.zeros(83,np.int64)
    tag=0;deep=0
    for seed in range(start,stop):
        deck=root(seed)
        for di in range(2 if fixed else 82):
            d=(30 if di==0 else 33) if fixed else di+1
            z=origins(deck,word,d)
            for si in range(1 if fixed else 83):
                s=(11 if di==0 else 8) if fixed else si
                if (d+s)%83==0:continue
                tag+=1
                depth=screen(z,d,s,stamps,tag)
                deep=max(deep,depth)
                if depth==len(word):hits.append((seed,d,s))
    return tag,deep,hits


def plant(rows,seed,d,s,read_seed):
    rng=np.random.default_rng(read_seed)
    delta=(d+s)%83
    # Greedy independent set in shuffled slot order, rather than a contiguous alphabet.
    H=[]
    for h in rng.permutation(83).tolist():
        if (h-delta)%83 not in H and (h+delta)%83 not in H:H.append(h)
    deck=root(seed).tolist()
    ct=[]
    for row in rows:
        a=deck.copy()
        out=[]
        for i in rng.choice(H,len(row)):
            out.append(a[i]);j=(i+d)%83
            a[i],a[j]=a[j],a[i]
            a=a[-s:]+a[:-s] if s else a
        ct.append(out)
    return ct,H,hashlib.sha256(bytes(deck+[d,s]+H)).hexdigest()


def validate(rows,hits):
    out=[]
    for seed,d,s in hits:
        a=root(seed)
        H=set()
        learned=set()
        survived=True
        for i,row in enumerate(rows):
            z=origins(a,np.array(row),d)
            heads={(int(u)+t*s)%83 for t,u in enumerate(z)}
            if i==7:learned=H.copy()
            H.update(heads)
            if any((h+d+s)%83 in H for h in H):
                survived=False;break
        if survived:out.append([seed,d,s,len(H),H==learned])
    return out


def main():
    source=ROOT/'data/corpus.json'
    rows=list(json.loads(source.read_text())['full'].values())
    rng=np.random.default_rng(1917)
    ren=rng.permutation(83).tolist()
    result={}
    for frame in (0,1):
        target=[r[frame:] for r in rows]
        ct,H,sha=plant(target,2345,30,11,1917+frame)
        for name,data in [('eyes',target),('renamed',[[ren[x] for x in r] for r in target]),('plant',ct)]:
            budgets=[(0,4096,False)]
            if name!='plant':budgets.extend((b,b+604800,True) for b in WEEKS)
            items=[]
            for lo,hi,fixed in budgets:
                tested,depth,hits=scan(np.array(data[0]),lo,hi,fixed)
                keys=validate(data,hits)
                items.append(dict(lo=lo,hi=hi,fixed=fixed,tests=tested,depth=depth,E1=len(hits),keys=keys))
            if name=='plant':
                assert len(items[0]['keys'])==1 and items[0]['keys'][0][:3]==[2345,30,11]
                items[0].update(planted_key=sha,K=len(H))
            result[f'{frame}/{name}']=items
            print(frame,name,[(x['depth'],x['E1'],len(x['keys'])) for x in items],flush=True)
    # A withheld positive in each timestamp interval, tested with the full selection budget.
    for j,b in enumerate(WEEKS):
        d,s=FIXED[j]
        ct,H,sha=plant(rows,b+345678,d,s,2917+j)
        total,depth,hits=scan(np.array(ct[0]),b,b+604800,True)
        survivors=validate(ct,hits)
        assert len(survivors)==1 and survivors[0][:3]==[b+345678,d,s]
        result[f'weekplant{j}']=dict(planted_key=sha,K=len(H),tests=total,keys=survivors)
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(results=result,hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path)},coordinates='Raw[0,end) or raw[1,end), reset at start in each panel. E1 rejection; surviving seven-panel head union frozen before W4/E5. Previously exposed.',fixed=FIXED,rename=ren)))
if __name__=='__main__':main()
