"""Body-word compatibility with the permutation induced by two different first reads."""
from itertools import combinations, permutations
from pathlib import Path
import random, sys, hashlib, json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus

def swap(v,a,b):
    return b if v==a else a if v==b else v

def partners(n,a,b,pivot):
    for x in range(n):
        for y in range(n):
            if pivot:
                if x==y and x not in (a,b):
                    yield x,y
            elif x!=a and y!=b and x!=y and (x,y)!=(b,a):
                yield x,y

def analyze(A,B,n,pivot):
    a,b=A[0],B[0]
    live=list(partners(n,a,b,pivot))
    extent=min(len(A),len(B))
    for t in range(1,extent):
        before=live
        live=[(x,y) for x,y in before if swap(A[t],a,x)==swap(B[t],b,y)]
        if not live:
            return dict(first_incompatible=t,last_candidates=len(before),example=before[0])
    return dict(first_incompatible=None,last_candidates=len(live),example=live[0])

def physical(rng,n,pivot):
    deck=list(range(n))
    rng.shuffle(deck)
    # The same slot shuffle follows each swap. A fixed rotation by one suffices.
    a,b=rng.sample(range(n-1),2)
    word=[rng.randrange(n-1) for _ in range(30)]
    rows=[]
    for h0 in [a,b]:
        state=deck.copy()
        ct=[]
        for h in [h0,*word]:
            ct.append(state[h])
            j=n-1 if pivot else (h+1)%n
            state[h],state[j]=state[j],state[h]
            state=state[-1:]+state[:-1]
        rows.append(ct)
    return rows

def main():
    corpus=load_corpus()
    names=list(corpus)
    rng=random.Random(1034)
    result={}
    for model,pivot in [('fixed_distance',False),('fixed_pivot',True)]:
        for _ in range(100):
            A,B=physical(rng,7,pivot)
            assert analyze(A,B,7,pivot)['first_incompatible'] is None
        # Independent literal geometry oracle over every seven-card starting permutation.
        seen=set()
        for deck in permutations(range(7)):
            i,j=deck.index(0),deck.index(1)
            if pivot and 6 in (i,j):continue
            seen.add((deck[6],deck[6]) if pivot else (deck[(i+1)%7],deck[(j+1)%7]))
        assert seen==set(partners(7,0,1,pivot))
        result[model]={}
        for u,v in combinations(names,2):
            A,B=corpus[u],corpus[v]
            assert A[0]!=B[0]
            mismatch=next(i for i in range(1,min(len(A),len(B))) if A[i]!=B[i])
            result[model][u+'/'+v]=dict(first_visible=mismatch,**analyze(A,B,83,pivot))
    # Construct an ordinary full-read physical key for the exceptional prefix.
    A,B=corpus['E4'],corpus['E5']
    x,y=result['fixed_distance']['E4/E5']['example']
    deck=[A[0],x,B[0],y]
    assert len(set(deck))==4
    deck.extend(v for v in range(83) if v not in deck)
    def decrypt(row):
        state=deck.copy()
        heads=[]
        for c in row:
            h=state.index(c)
            heads.append(h)
            j=(h+1)%83
            state[h],state[j]=state[j],state[h]
            state=state[-1:]+state[:-1]
        return heads
    left,right=decrypt(A[:23]),decrypt(B[:23])
    assert left[1:22]==right[1:22] and left[22]!=right[22]
    keybytes=bytes(deck)
    result['physical_example']=dict(D=1,S=1,K=83,deck=deck,key_sha256_raw_bytes=hashlib.sha256(keybytes).hexdigest(),heads_E4=left,heads_E5=right)
    result['coordinates']='zero-based, header-inclusive, half-open intervals'
    result['sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [ROOT/'data/corpus.json',Path(__file__)]}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    for pair in result['fixed_distance']:
        r=result['fixed_distance'][pair];p=result['fixed_pivot'][pair]
        if r['first_incompatible']!=r['first_visible'] or p['first_incompatible']!=r['first_incompatible']:
            print(pair,r['first_visible'],r['first_incompatible'],p['first_incompatible'])
if __name__=='__main__':main()

