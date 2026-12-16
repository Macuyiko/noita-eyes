"""Audit the marker-only commuting model and small binary-class orbit verdicts."""
import itertools
from hashlib import sha256
import json
from pathlib import Path
import random
from commuting_binary_crib import charts,masks,verify_component

HERE=Path(__file__).resolve().parent


def markers(word,ct):
    pos={}
    eq=[]
    non=[]
    r=0
    for i,(a,c) in enumerate(zip(word,ct)):
        if a==' ':
            if c in pos:
                x,y=pos[c]
                eq.append((i-r-x,r-y))
            else:pos[c]=(i-r,r)
            r+=1
        else:non.append((c,i-r,r))
    for k in range(len(pos),84):
        if not k:continue
        for a in range(1,k+1):
            if k%a:continue
            d=k//a
            if any(y%d for x,y in eq):continue
            for b in range(a):
                if any((x-(y//d)*b)%a for x,y in eq):continue
                mapped={c:((x-(y//d)*b)%a,y%d) for c,(x,y) in pos.items()}
                if len(set(mapped.values()))==len(pos) and all(mapped.get(c)!=((x-(y//d)*b)%a,y%d) for c,x,y in non):
                    return k,a,b,d


def brute(word,ct,n):
    chars=sorted(set(word))
    perms=list(itertools.permutations(range(n)))
    for f in perms:
        for g in perms:
            if any(f[g[x]]!=g[f[x]] for x in range(n)):continue
            orbit=[0]
            for x in orbit:
                for y in [f[x],g[x]]:
                    if y not in orbit:orbit.append(y)
            if len(orbit)!=n:continue
            for bits in itertools.product((0,1),repeat=len(chars)-1):
                classes=dict(zip(chars,(0,*bits)))
                state=list(range(n))
                heads={}
                for a,c in zip(word,ct):
                    h=state.index(c)
                    if heads.setdefault(a,h)!=h:break
                    move=(f,g)[classes[a]]
                    state=[move[x] for x in state]
                else:
                    if len(set(heads.values()))==len(heads):return True
    return False


def main():
    source=HERE.parent/'data/corpus.json'
    quote=HERE/'naugam_transcribing_scan.json'
    data=json.loads(source.read_bytes())['full']
    text=json.loads(quote.read_bytes())['quote'].replace('\n',' ')
    rng=random.Random(1856)
    calibration=[]
    for n in (4,5):
        number=0
        while number<36:
            word=''.join(rng.choices('abc',k=14))
            perm=rng.sample(range(n),n)
            heads=rng.sample(range(n),3)
            t=0
            ct=[]
            for ch in word:
                ct.append(perm[(t+heads[ord(ch)-97])%n])
                t+=2 if ch=='c' else 1
            if number%2:ct[rng.randrange(len(ct))]=rng.randrange(n)
            gs=charts(word,ct,'all')
            if len(gs)!=1:continue
            graph=gs[0]
            dim=len(graph[0][0])
            eq=list(graph[2])
            # Enumerate binary masks directly; also check every true mask
            # survives modular prefilter whenever its determinant constraint applies.
            yes=False
            from math import gcd
            for tail in itertools.product((0,1),repeat=dim-1):
                mask=(0,*tail)
                if verify_component(graph,mask,[n]):
                    yes=True
                    p=2 if n==4 else 5
                    if (n//gcd(n,gcd(*(sum(v) for v in eq))))%p==0:
                        assert mask in set(masks(eq,dim,p))
            assert yes==brute(word,ct,n)
            calibration.append(yes)
            number+=1
    counts={}
    for tag in ('target','rotated'):
        counts[tag]={}
        for name,row in data.items():
            ct=row[1:]
            if tag=='rotated':ct=ct[len(ct)//2:]+ct[:len(ct)//2]
            counts[tag][name]=[i for i in range(len(text)-len(ct)+1) if markers(text[i:i+len(ct)],ct)]
    e3=text[42:42+len(data['E3'])-1]
    spans=[]
    for i,j in [(41,62),(34,55)]:
        chars=e3[i-1:j-1]
        assert e3[i-1]==e3[j-1]==' ' and chars.count(' ')==4 and len(chars)==21
        spans.append([i,j,data['E3'][i],data['E3'][j]])
    assert spans==[[41,62,2,2],[34,55,40,39]]
    return dict(marker_only=counts,small_tests=len(calibration),small_yes=sum(calibration),
                e3_spans=spans,source_offset_at_raw1=42,seed=1856,coords='raw0, source offsets zero-based',
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,quote,Path(__file__),HERE/'commuting_binary_crib.py')})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
