"""Three changed slots force many unconditional lag-two input pairs."""
from pathlib import Path
import random,json,hashlib,itertools
from collections import Counter,defaultdict
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
def matching(dom):
    owner={}
    def augment(i,seen):
        for j in dom[i]:
            if j in seen:continue
            seen.add(j)
            if j not in owner or augment(owner[j],seen):
                owner[j]=i;return True
        return False
    return sum(augment(i,set()) for i in sorted(dom,key=lambda i:len(dom[i])))
def bound(n,k):return max(0,3*k-n-3)
def verify(a,b,H,flags):
    m=(a,b);n=len(a);k=len(H)
    assert sorted(a)==sorted(b)==list(range(n))
    D={i for i in range(n) if a[i]!=b[i]}
    assert len(D)==3
    T={x:m[flags[x]][x] for x in H}
    assert not set(T.values())&H
    forced={x:{a[y]} for x,y in T.items() if y not in D and a[y] in H}
    assert matching(forced)>=bound(n,k)
    assert len(set(T.values()))>=k-1
    return forced
def witness(k):
    # Three paths start readable and end in reserve. The first 83-2k gaps are longer.
    parts=[k//3+(i<k%3) for i in range(3)]
    H=set();starts=[];ends=[];n=0;extra=83-2*k
    for p in parts:
        starts.append(n)
        for t in range(p):
            H.add(n);n+=2
            if t+1<p and extra:n+=1;extra-=1
        ends.append(n-1)
    assert n==83
    a=list(range(1,84));b=a[:]
    for j,x in enumerate(ends):a[x]=starts[(j+1)%3];b[x]=starts[(j-1)%3]
    f=[i%3==0 for i in range(83)]
    d=verify(a,b,H,f)
    assert len(d)==bound(83,k) and len({f[i] for i in H})==2
    return a,b,H,f
def check(pt,ct,k):
    pos=defaultdict(set);neg=defaultdict(set);sig=set();bad=False
    for r,s in zip(pt,ct,strict=True):
        assert len(r)==len(s)
        for t in range(len(r)-2):
            x,y=r[t],r[t+2]
            if s[t]==s[t+2]:
                pos[x].add(y);sig.add(tuple(r[t:t+3]))
            else:neg[x].add(y)
    if any(tuple(r[t:t+3]) in sig and s[t]!=s[t+2] for r,s in zip(pt,ct) for t in range(len(r)-2)):bad=True
    ambiguous=set()
    for x,ys in pos.items():
        if len(ys)>1:ambiguous.update(ys)
        ambiguous.update(ys&neg[x])
    # Whenever x has multiple targets or a failure on the same pair,
    # its first landing is a differing source. All positive targets are differing destinations.
    for x,ys in pos.items():
        if ys&neg[x]:ambiguous.update(ys)
    dom={}
    for x in range(k):
        dom[x]=[y for y in range(k) if (not pos.get(x) or pos[x]=={y}) and y not in neg.get(x,())]
    return not bad,len(ambiguous)<=3,matching(dom)>=bound(83,k)
def encode(pt,key,rng):
    a,b,H,f=key
    slots=rng.sample(sorted(H),len(H));root=rng.sample(range(83),83)
    out=[]
    for row in pt:
        r=[];d=root[:]
        for x in row:
            h=slots[x];r.append(d[h]);prev=d[:]
            for i,j in enumerate((a,b)[f[h]]):d[j]=prev[i]
        out.append(r)
    return out,bytes(slots+root)
def small():
    n=7;k=4;H=set(range(k));count=0
    # every base and relative 3-cycle, all legal first landings
    for a in itertools.permutations(range(n)):
        for i,j,l in itertools.combinations(range(n),3):
            for x,y in [(j,l),(l,j)]:
                b=list(a);b[i],b[x],b[y]=a[x],a[y],a[i]
                opts=[[bit for bit,m in enumerate((a,b)) if m[h] not in H] for h in range(k)]
                for flags in itertools.product(*opts):
                    verify(a,b,H,flags);count+=1
    return count
def main():
    data=json.loads(C.read_bytes())['full'];ct=[r[1:] for r in data.values()]
    rng=random.Random(2128)
    report=dict(seed=2128,small=small(),coords='raw[1,end), zero based header inclusive, exposed; all nine panels',positive=[[p,t] for p,r in data.items() for t in range(1,len(r)-2) if r[t]==r[t+2]],witness={},results={})
    files=[P,C]
    for k in (33,35,37,39,41):
        a,b,H,f=witness(k)
        report['witness'][k]=dict(a=a,b=b,H=sorted(H),f=f,bound=bound(83,k),hash=hashlib.sha256(bytes(a+b+sorted(H)+f)).hexdigest())
    for name,file in [('en','english_grimm_source/en_space.txt'),('fi','lumikki_rank_source/fi_space.normalized.txt')]:
        src=P.parent/file;files.append(src)
        s=' '.join(src.read_text(encoding='utf8').split())
        text=list(map(sorted(set(s)).index,s))
        alph=max(text)+1
        for k in (37,41):
            key=witness(k);counts=Counter();hashes=hashlib.sha256()
            for j in range(256):
                pt=[]
                for i,r in enumerate(ct):
                    t=rng.randrange(len(text)-len(r)+1)
                    x=text[t:t+len(r)]
                    if i:
                        other=max(range(i),key=lambda l:next((z for z,(u,v) in enumerate(zip(ct[l],r)) if u!=v),0))
                        q=next(z for z,(u,v) in enumerate(zip(ct[other],r)) if u!=v)
                        x[:q]=pt[other][:q]
                        used={pt[m][q] for m in range(i) if ct[m][:q]==r[:q]}
                        while x[q] in used:x[q]=(x[q]+1)%(alph)
                        for m in range(i):
                            u=next(t for t,(a,b) in enumerate(zip(ct[m],r)) if a!=b)
                            assert x[:u]==pt[m][:u] and x[u]!=pt[m][u]
                    pt.append(x)
                    hashes.update(t.to_bytes(4,'little')+bytes(x))
                ok=check(pt,ct,k)
                counts['signature']+=ok[0];counts['ambiguous']+=ok[1];counts['matching']+=ok[2];counts['joint']+=all(ok)
                if j<16:
                    y,z=encode(pt,key,rng);hashes.update(z)
                    assert all(check(pt,y,k));counts['plants']+=1
            report['results'][name+str(k)]=dict(counts=counts,draws=256,hash=hashes.hexdigest())
            print(name,k,counts,flush=True)
    report['hashes']={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in files}
    print(report['small'])
    P.with_suffix('.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()

