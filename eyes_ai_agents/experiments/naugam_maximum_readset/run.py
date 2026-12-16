import hashlib
import itertools
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def frame(n,t,r):
    k=n//2;R={(r+2*j*t)%n for j in range(k)};a=(-pow(2*t,-1,n))%n;b=(k-1-a*r)%n
    f=[(a*x+b)%n for x in range(n)]
    assert {f[x]for x in R}==set(range(k))and a*t%n==k
    return R,a,f
def move(deck,h,d,s):
    emitted=deck[h];deck=deck[:];j=(h+d)%len(deck);deck[h],deck[j]=deck[j],deck[h]
    return emitted,deck[-s:]+deck[:-s]if s else deck
def push(deck,f):
    out=[None]*len(deck)
    for x,y in enumerate(f):out[y]=deck[x]
    return out

def main():
    start=time.monotonic();corp=ROOT/'data/corpus.json';assert sha(corp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    actual=json.loads(corp.read_bytes());assert sum(len(actual['full'][n])for n in actual['names'])==1036
    tiny=[];moves=0
    for n in (3,5,7,11,13):
        k=n//2;sets=0
        for t in range(1,n):
            brute={tuple(q)for q in itertools.combinations(range(n),k)if not(set(q)&{(x+t)%n for x in q})}
            expected={tuple(sorted(frame(n,t,r)[0]))for r in range(n)}
            assert brute==expected and len(brute)==n;sets+=len(brute)
            for r in range(n):
                R,a,f=frame(n,t,r);key=list(range(n));other=push(key,f)
                for d in range(n):
                    s=(t-d)%n
                    for h in R:
                        out,child=move(key,h,d,s);out2,child2=move(other,f[h],a*d%n,a*s%n)
                        assert out==out2 and push(child,f)==child2;moves+=1
        tiny.append(dict(n=n,sets=sets))
    fixtures=[];steps=0
    for t in range(1,83):
        for r in range(83):
            R,a,f=frame(83,t,r);d=(r+3*t)%83;s=(t-d)%83
            rng=random.Random(864000+83*t+r);key=list(range(83));rng.shuffle(key)
            left=key[:];right=push(key,f);heads=sorted(R);word=[heads[(7*j+r+t)%41]for j in range(8)]
            outputs=[]
            for h in word:
                before=left[:];out,left=move(left,h,d,s);out2,right=move(right,f[h],a*d%83,a*s%83)
                assert out==out2 and push(left,f)==right
                assert before.index(out)==h and 0<=f[h]<41
                outputs.append(out);steps+=1
            fixtures.append(dict(t=t,r=r,d=d,s=s,normalized_d=a*d%83,normalized_s=a*s%83,root_sha256=hashlib.sha256(bytes(key)).hexdigest(),outputs=outputs))
    gaps=[3]*9+[2]*28;read=[];x=0
    for gap in gaps:read.append(x);x+=gap
    assert x==83 and len(read)==37
    R=set(read);assert not R&{(x+1)%83 for x in R}
    assert all((x-1)%83 in R or(x+1)%83 in R for x in set(range(83))-R)
    assert not any(R<=frame(83,1,r)[0]for r in range(83))
    out,deck=move(list(range(83)),0,1,0);out2,_=move(deck,1,1,0);assert out==out2
    result=dict(status='PASS',tiny=tiny,tiny_full_move_checks=moves,full83_frames=len(fixtures),full83_steps=steps,fixtures=fixtures,
        smaller37_maximal_read_set=read,invalid_read_set_double=[out,out2],seconds=time.monotonic()-start,
        actual_fit=False,hashes={str(p.relative_to(ROOT)):sha(p)for p in [corp,HERE/'PLAN.md',HERE/'THEOREM.md',HERE/'run.py']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n');print({k:v for k,v in result.items()if k not in ('fixtures','hashes')},flush=True)

if __name__=='__main__':main()
