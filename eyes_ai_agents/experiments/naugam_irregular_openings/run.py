"""Necessary common-root matchings with at most one passive opening for each card."""
import hashlib,itertools,json,random,time
from collections import Counter
from functools import lru_cache
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
N=83
ALL=(1<<N)-1
def rot(bits,k):
    k%=N
    return ((bits<<k)|(bits>>(N-k)))&ALL
def shapes():
    ans={}
    for a,b,c in itertools.combinations(range(40),3):
        gaps=(b-a,c-b,40+a-c)
        sig=min(gaps,gaps[1:]+gaps[:1],gaps[2:]+gaps[:2])
        if sig in ans:continue
        x=0;mask=0
        for i in range(40):
            mask|=1<<x
            x=(x+41*(2+(i in (0,sig[0],sig[0]+sig[1]))))%83
        assert x==0 and mask.bit_count()==40 and not(mask&rot(mask,41))
        ans[sig]=mask
    assert len(ans)==247
    return sorted(ans.items())
def suffix(row,H):
    # Reverse each card's possible locations from the end to just before raw2.
    # Between emissions, the same nonhit predecessor relation applies at every step.
    @lru_cache(None)
    def back(m,gap):
        for _ in range(gap):
            base=rot(m,-8)
            new=base|rot(base&H,33)
            if new==m:break
            m=new
        return m
    ans=[]
    for c in range(N):
        m=ALL;t=len(row)
        for i in reversed([k for k in range(2,len(row)) if row[k]==c]):
            m=rot(back(m,t-1-i),-41)&H;t=i
        ans.append(back(m,t-2))
    return ans
def available(m,q,c,second):
    m=rot(m,-8);j=(q+33)%83
    if ((m>>q)^(m>>j))&1:m^=(1<<q)|(1<<j)
    m=(m&(1<<q)) if c==second else (m&~(1<<q))
    return rot(m,-8)
def domains(suffixes,H,q,first,second):
    result=[]
    for c,panels in enumerate(suffixes):
        zeros=ALL;one=0
        for a,tail in zip(first,panels):
            default=available(tail,q,c,second)
            if c==a:
                active=rot(default,-33)&H
                zeros&=active;one&=active
            else:
                passive=rot(default&H,33)
                one=(one&default)|(zeros&passive)
                zeros&=default
        result.append(one|zeros)
    return result
def perfect(dom):
    if 0 in dom:return False
    owner=[-1]*N
    def augment(c):
        nonlocal seen
        opts=dom[c]&~seen
        while opts:
            b=opts&-opts;opts-=b
            if b&seen:continue
            seen|=b;p=b.bit_length()-1
            if owner[p]<0 or augment(owner[p]):
                owner[p]=c;return True
        return False
    for c in sorted(range(N),key=lambda c:dom[c].bit_count()):
        seen=0
        if not augment(c):return False
    return True
def plant(H,lengths):
    rng=random.Random(101700)
    heads=[p for p in range(N) if H>>p&1]
    key=rng.sample(range(N),N);q=heads[10];root=(q-8)%N
    first=rng.sample([p for p in heads if root not in (p,(p+33)%N)],9)
    rows=[]
    for h0,n in zip(first,lengths):
        deck=key.copy();row=[]
        for i in range(n):
            h=h0 if i==0 else q if i==1 else rng.choice(heads)
            row.append(deck[h]);j=(h+33)%N;deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-8:]+deck[:-8]
        rows.append(row)
    return rows,key,q
def scan(rows,truth=None):
    assert sum(map(len,rows))==1036
    first=[r[0] for r in rows];second=rows[0][1]
    assert all(r[1]==second for r in rows) and len(set(first))==9 and second not in first
    results=[];tested=0
    for sig,H in shapes():
        tails=list(zip(*(suffix(row,H) for row in rows)))
        qs=[];empties=0
        for q in range(N):
            if not H>>q&1:continue
            dom=domains(tails,H,q,first,second)
            if truth and (sig,q)==(truth[0],truth[1]):
                assert all(dom[c]>>p&1 for p,c in enumerate(truth[2]))
                tested+=1
            if 0 in dom:empties+=1
            elif perfect(dom):qs.append(q)
        results.append(dict(shape=sig,surviving_second=qs,empty_domain=empties))
    assert tested==int(truth is not None)
    return results
if __name__=='__main__':
    path=ROOT/'data/corpus.json';data=json.loads(path.read_text());real=[data['full'][k] for k in data['names']]
    sig,H=shapes()[123];rows,key,q=plant(H,list(map(len,real)))
    for name,rs,tr in [('plant',rows,(sig,q,key)),('actual',real,None)]:
        t=time.monotonic();out=scan(rs,tr)
        record=dict(corpus_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),rows_sha256=hashlib.sha256(bytes(sum(rs,[]))).hexdigest(),key_sha256=hashlib.sha256(bytes(key)).hexdigest() if tr else None,plant_q=q if tr else None,plant_shape=sig if tr else None,results=out,seconds=time.monotonic()-t)
        (HERE/(name+'.json')).write_text(json.dumps(record,separators=(',',':')))
        print(name,sum(bool(x['surviving_second']) for x in out),sum(len(x['surviving_second']) for x in out),flush=True)
