"""Minimum transposition distance between completions of two partial bijections."""
import hashlib,itertools,json,random
from pathlib import Path
HERE=Path(__file__).resolve().parent

def bijection(pairs):
    f={};g={}
    for x,y in pairs:
        if f.get(x,y)!=y or g.get(y,x)!=x:return None
        f[x]=y;g[y]=x
    return f

def rank(a,b):
    # Alternating paths of length e cost floor(e/2), cycles cost e/2-1.
    # Shared edges are completed two-edge cycles of cost zero.
    adj={}
    for f in (a,b):
        for x,y in f.items():
            l=(0,x);r=(1,y)
            adj.setdefault(l,[]).append(r);adj.setdefault(r,[]).append(l)
    seen=set();total=0
    for v in adj:
        if v in seen:continue
        stack=[v];degrees=[]
        while stack:
            w=stack.pop()
            if w in seen:continue
            seen.add(w);degrees.append(len(adj[w]));stack.extend(adj[w])
        e=sum(degrees)//2
        total+=e//2-int(min(degrees)==2)
    return total

def test(anchor,a,b):
    out=[]
    for i in range(len(a)):
        before=bijection([*anchor,*zip(a[:i],b[:i])])
        after=bijection(zip(a[i+1:],b[i+1:]))
        out.append(None if before is None or after is None else rank(before,after))
    return out

def distance(p,q):
    nextlabel=dict(zip(p,q));seen=set();cycles=0
    for x in p:
        if x not in seen:
            cycles+=1
            while x not in seen:seen.add(x);x=nextlabel[x]
    return len(p)-cycles

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'forward_eye_prediction.json'
    obj=json.loads(source.read_bytes());rows=[obj['full'][s] for s in obj['names']]
    pr=json.loads(prior.read_bytes());rng=random.Random(1873)
    oracle=0
    for n in (3,5):
        perms=list(itertools.permutations(range(n)))
        if n==3:
            partials={tuple((i,p[i]) for i in range(n) if mask>>i&1) for p in perms for mask in range(1<<n)}
            pairs=itertools.product(partials,repeat=2)
        else:
            pairs=[tuple(tuple((i,p[i]) for i in range(n) if rng.randrange(2)) for p in rng.choices(perms,k=2)) for _ in range(100)]
        for a,b in pairs:
            A=[p for p in perms if all(p[i]==v for i,v in a)]
            B=[p for p in perms if all(p[i]==v for i,v in b)]
            assert rank(dict(a),dict(b))==min(distance(p,q) for p in A for q in B)
            oracle+=1
    # Positive fork gate: independent initial decks, common rotate, input-indexed swap.
    n=83;left=rng.sample(range(n),n);right=rng.sample(range(n),n)
    key=hashlib.sha256(bytes(left+right)).hexdigest()
    a=[];b=[];pivot=36
    for t in range(52):
        x=rng.randrange(35);y=(x+1)%35 if t==pivot else x
        for deck,h,row in ((left,x,a),(right,y,b)):
            row.append(deck[h]);j=(h+33)%n;deck[h],deck[j]=deck[j],deck[h];deck[:]=deck[-8:]+deck[:-8]
    gate=test(list(zip(a[:32],b[:32])),a[32:],b[32:])
    assert gate[pivot-32] is not None and gate[pivot-32]<=2
    cases=[]
    for e in pr['frozen']:
        j,i,t,p=e['j'],e['i'],e['start'],e['source']
        length=next(v['length'] for v in pr['target'] if (v['j'],v['t'])==(j,t))
        anchor=list(zip(rows[i][p-length:p],rows[j][t-length:t]))
        a,b=rows[i][p:p+16],rows[j][t:t+16]
        controls=[test(anchor,a[:1]+a[1+d:]+a[1:1+d],b) for d in range(1,15)]
        cases.append(dict(i=i,j=j,source=p,start=t,training=length,ranks=test(anchor,a,b),first_excluded=next((k for k in range(1,17) if not any(r is not None and r<=2 for r in test(anchor,a[:k],b[:k]))),None),controls=controls))
    return dict(results=cases,oracle=oracle,gate=gate,seed=1873,plantkey=key,
                frame='raw header-inclusive start/source; rank index is free pivot offset, null means a segment is not injective',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,Path(__file__))})

if __name__=='__main__':print(json.dumps(main()))

