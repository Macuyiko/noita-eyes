"""Screen chart domains across relative rotations, then verify exact joint slot packing."""
import hashlib
import itertools
import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from wheel_repeat_sites import fit
from wheel_sparse_repeats import corpus,rows,source,wins

here=Path(__file__).resolve().parent
prior=here/"wheel_repeat_sites.json"
old=json.loads(prior.read_bytes())
panels=["W1","E2"]
starts=[30,35]
windows=[rows["W1"][30:90],rows["E2"][35:98]]
allmask=(1<<83)-1
ordinary=[sum(1<<((s+k)%83) for k in range(1,42)) for s in range(83)]
def rotate(x,d):return ((x<<d)|(x>>(83-d)))&allmask

def links(indices):
    out=[]
    for wi in indices:
        p,t,q,s,n=wins[wi]
        a=rows[p][t:t+n]
        i,j=panels.index(p),panels.index(q)
        out.extend(((i,t+k-starts[i]),(j,s+k-starts[j])) for k,c in enumerate(a) if a.count(c)>1)
    return out

def domains(ct,b,events):
    d={};s=0
    for i,c in enumerate(ct):
        x=d.get(c,allmask)&((1<<s) if i in events else ordinary[s])
        if not x:return None
        d[c]=x
        s=(s+(b if i in events else 42))%83
    return d

def match(d):
    owner={}
    def place(c,seen):
        x=d[c]
        while x:
            bit=x&-x;x-=bit
            if bit in seen:continue
            seen.add(bit)
            if bit not in owner or place(owner[bit],seen):
                owner[bit]=c
                return True
        return False
    return all(place(c,set()) for c in sorted(d,key=lambda c:d[c].bit_count()))

def shifts(left,right):
    possible=allmask
    for c in sorted(left.keys()&right.keys(),key=lambda c:left[c].bit_count()*right[c].bit_count()):
        x,y=left[c],right[c]
        if x.bit_count()+y.bit_count()>83:continue
        a=0
        while x:
            bit=x&-x;x-=bit
            # Place the right slot at this left slot. Difference mask formed
            # from the negated right coordinates; cached across the left bits.
            a|=rotate(neg(y),bit.bit_length()-1)
        possible&=a
        if not possible:break
    return [s for s in range(83) if possible>>s&1]

from functools import lru_cache
@lru_cache(maxsize=16384)
def neg(x):
    ans=0
    while x:
        bit=x&-x;x-=bit
        ans|=1<<((1-bit.bit_length())%83)
    return ans

def work(b):
    within=links([0,6]);cross=within+links([2])
    out={}
    for nw,ne in ((1,0),(1,1),(2,0),(1,2),(2,1),(3,0)):
        ls=[];rs=[]
        for w in itertools.combinations(range(len(windows[0])),nw):
            if not any(54<=i+30<68 for i in w):continue
            if nw==1 and w[0]+30 not in old["free"][str(2*b)]:continue
            ld=domains(windows[0],b,w)
            if ld and match(ld):ls.append((w,ld))
        for e in itertools.combinations(range(len(windows[1])),ne):
            rd=domains(windows[1],b,e)
            if rd and match(rd):rs.append((e,rd))
        counts=[0,0,0];first=[None]*3;configs=[]
        offsets=0
        for w,ld in ls:
            for e,rd in rs:
                events={(0,i) for i in w}|{(1,i) for i in e}
                for d in shifts(ld,rd):
                    offsets+=1
                    combined=ld.copy()
                    for c,x in rd.items():combined[c]=combined.get(c,allmask)&rotate(x,d)
                    if not match(combined):continue
                    configs.append([w,e,d])
                    for i,edges in enumerate(([],within,cross)):
                        if i==0 and first[0] is not None:key=True
                        else:key=fit(windows,edges,b,events,[0,d])
                        if key is None:
                            assert i>0
                            break
                        counts[i]+=1
                        if first[i] is None:first[i]=dict(w=w,e=e,offset=d,chart=key)
        out[f"{nw}+{ne}"]=dict(counts=counts,domain_survivors=offsets,first=first,free_configs=configs)
    return b,out

if __name__=="__main__":
    rng=random.Random(1715);deck=rng.sample(range(83),83)
    pt=[rng.choices(range(1,42),k=60),rng.choices(range(1,42),k=63)]
    pt[0][31]=0
    for i in (0,3,7):pt[1][i+17]=pt[0][i]
    plant=[]
    for s,word in zip((0,19),pt):
        ct=[]
        for h in word:
            ct.append(deck[(s+h)%83]);s=(s+(12 if h==0 else 42))%83
        plant.append(ct)
    d1=domains(plant[0],12,[31]);d2=domains(plant[1],12,[])
    assert 19 in shifts(d1,d2)
    assert set(shifts(d1,d2))=={s for s in range(83) if all(d1[c]&rotate(d2[c],s) for c in d1.keys()&d2.keys())}
    assert fit(plant,[((0,i),(1,i+17)) for i in (0,3,7)],12,{(0,31)},[0,19])
    with ProcessPoolExecutor(max_workers=8) as pool:out=dict(pool.map(work,range(1,42)))
    for k in ("1+0","1+1","2+0","1+2","2+1","3+0"):
        print(k,[sum(r[k]["counts"][i] for r in out.values()) for i in range(3)])
    out["scope"]="W1 raw[30,90), E2 raw[35,98). Normalized first rotation zero, second free; shared chart, 41 allowed exceptional rates. Exhaust total <=3 (W1 at least one). Counts are (rate, exception sites, relative rotation) tuples with a physical chart, not numbers of keys. Full local CT, within-panel sparse ties or within plus W1/E2 sparse ties. All exposed."
    out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prior,source,corpus,here/"wheel_repeat_sites.py",Path(__file__))}
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
