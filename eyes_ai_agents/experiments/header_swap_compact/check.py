from pathlib import Path
import sys,random,json,hashlib
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT),str(HERE.parent/'naugam_passage_slots')]
from eyes import load_corpus
from merge import merged
N,K=83,37

def swap(c,a,b):
    return b if c==a else a if c==b else c

def encrypt(key,d,s,heads):
    deck=key.copy()
    ct=[]
    for h in heads:
        ct.append(deck[h])
        j=(h+d)%N
        deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-s:]+deck[:-s]
    return ct

def decrypt(key,d,s,row):
    deck=key.copy()
    heads=[]
    for c in row:
        h=deck.index(c)
        if h>=K:break
        heads.append(h)
        j=(h+d)%N
        deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-s:]+deck[:-s]
    assert encrypt(key,d,s,heads)==row[:len(heads)]
    return heads

def search(A,B):
    rng=random.Random(1035)
    a,b=A[0],B[0]
    partners=[(x,y) for x in range(N) for y in range(N)
              if x!=a and y!=b and x!=y and (x,y)!=(b,a)
              and all(swap(u,a,x)==swap(v,b,y) for u,v in zip(A[1:],B[1:]))]
    for attempt in range(1,200001):
        d=rng.randrange(1,N)
        s=(rng.randrange(K,N-K+1)-d)%N
        x,y=rng.choice(partners)
        h,g=rng.sample(range(K),2)
        labels=[a,x,b,y]
        slots=[h,(h+d)%N,g,(g+d)%N]
        assign=dict(zip(labels,slots))
        if any(assign[c]!=p for c,p in zip(labels,slots)) or len(set(assign.values()))!=len(assign):continue
        # Track initial slot identities through E4. Assign labels lazily on first use.
        deck=list(range(N));occupied=set(slots)
        for c in A:
            if c not in assign:
                options=[p for p in deck[:K] if p not in occupied]
                if not options:break
                assign[c]=rng.choice(options)
                occupied.add(assign[c])
            h=deck.index(assign[c])
            if h>=K:break
            j=(h+d)%N
            deck[h],deck[j]=deck[j],deck[h]
            deck=deck[-s:]+deck[:-s]
        else:
            missing=iter(sorted(set(range(N))-set(assign)))
            inverse={p:c for c,p in assign.items()}
            key=[inverse[p] if p in inverse else next(missing) for p in range(N)]
            u,v=decrypt(key,d,s,A),decrypt(key,d,s,B)
            assert len(u)==len(v)==len(A) and u[1:]==v[1:]
            return dict(attempt=attempt,D=d,S=s,key=key,heads=[u,v],key_sha256=hashlib.sha256(bytes(key)).hexdigest())
    return None

def main():
    corpus=load_corpus()
    rng=random.Random(71035)
    key=list(range(N));rng.shuffle(key)
    heads=[rng.randrange(K) for _ in range(21)]
    plant=[encrypt(key,19,22,[first,*heads]) for first in [0,1]]
    r={}
    for tag,pair in [('plant',plant),('eyes',[corpus['E4'][:22],corpus['E5'][:22]])]:
        r[tag]=search(*pair)
        print(tag,r[tag] and (r[tag]['attempt'],r[tag]['D'],r[tag]['S']))
    if r['eyes']:
        f=r['eyes'];r['frozen_read_lengths']={k:len(decrypt(f['key'],f['D'],f['S'],v)) for k,v in corpus.items()}
        print(r['frozen_read_lengths'])
    # In either orientation 33's partner is 27 or 77. Both are observed headers.
    # For a given initial slot of 77, test the two possible header-slot chains.
    wide=merged(37)
    # Direct slot enumeration: at raw 21 both observed cards must occupy the
    # same slot just after their respective header swaps and before shared moves.
    for d in range(1,N):
        for p in range(K):
            feasible=any(swap(p,a,(a+d)%N)==(b+d)%N
                         for a in range(K) for b in range(K) if len({a,b,p})==3)
            assert feasible==((p-d)%N<K)
    counts=[]
    for mode in range(3):
        before=after=roots_before=roots_after=0
        for (d,s),(k,m) in wide.items():
            if k!=K or not m[mode]:continue
            before+=1
            old=[p for p in range(N) if m[mode]>>p&1]
            allowed=[]
            for p in old:
                # y=77 requires 33 at p-D; y=27 then x=77 requires 27 at p-D and 33 at p-2D.
                if p<K and (p-d)%N<K:allowed.append(p)
            roots_before+=len(old);roots_after+=len(allowed)
            after+=bool(allowed)
        counts.append([before,after,roots_before,roots_after])
    r.update(geometry_counts=counts,plant_key_sha256=hashlib.sha256(bytes(key)).hexdigest(),plant_pair=plant,
             coordinates='zero-based header-inclusive half-open',sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),ROOT/'data/corpus.json',HERE.parent/'naugam_passage_slots/eyes.masks',HERE.parent/'naugam_passage_slots/cap37.masks']})
    print(counts)
    (HERE/'result.json').write_text(json.dumps(r,indent=2)+'\n')
if __name__=='__main__':main()

