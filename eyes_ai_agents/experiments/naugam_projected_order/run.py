from pathlib import Path
from itertools import permutations,combinations
from collections import Counter
from fractions import Fraction
from math import factorial,comb
import hashlib,json,random,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus
C=load_corpus()
SPECS=[('H3','E4',68,'W4',71,34),('H5','W1',29,'E2',34,28),('H1','E2',39,'E2',74,32)]
def proj(permutation,labels):
    return tuple(x for x in permutation if x in labels)
def anchor(order,root):
    i=order.index(root);return order[i:]+order[:i]
def unseen_exact(pairs):
    f=dict(pairs);A=set(f);B=set(f.values());m=len(A);common=A&B
    if not common:return Fraction(1,factorial(m-1))
    root=min(common);others=sorted(A-{root})
    total=0
    for perm in permutations(others):
        x=(root,*perm);y=anchor(tuple(f[a] for a in x),root)
        shared=proj(x,common)
        if shared!=proj(y,common):continue
        weight=1
        for i,z in enumerate(shared):
            w=shared[(i+1)%len(shared)]
            left=(x.index(w)-x.index(z)-1)%m
            right=(y.index(w)-y.index(z)-1)%m
            weight*=comb(left+right,left)
        total+=weight
    return Fraction(total,factorial(len(A|B)-1))
def summaries():
    result={}
    for tag,n,i,m,j,l in SPECS:
        f=dict(zip(C[n][i:i+l],C[m][j:j+l]))
        pre=C[n][:i];other=C[m][:j]
        safe=[(x,y) for x,y in f.items() if x not in pre and y not in other]
        A=set(f);B=set(f.values());k=len(A&B);r=len(B-A);size=len(A)
        visits=sum(x in A for x in pre)+sum(x in B for x in other)
        volume=Fraction(2**visits*factorial(size-1)*comb(2*r,r),factorial(2*size-k-1)) if k else Fraction(2**visits,factorial(size-1))
        result[tag]=dict(untouched_edges=safe,exact_untouched=str(unseen_exact(safe)),size=size,intersection=k,visits=visits,full_upper=str(volume))
        with (HERE/(tag+'.in')).open('w') as fh:
            print(size,file=fh)
            for x,y in f.items():print(x,y,pre.count(x)+other.count(y),file=fh)
    return result
def step(circle,x,direction):
    i=circle.index(x);j=(i+direction)%len(circle)
    c=list(circle);c[i],c[j]=c[j],c[i];return tuple(c)
def orbit(order,visits,direction):
    states={anchor(order,min(order))}
    for x in visits:
        states|={anchor(step(s,x,direction),min(order)) for s in states}
    return states
def planted():
    rng=random.Random(1031);n=83;root=list(range(n));rng.shuffle(root)
    def drive(history):
        out=tuple(root)
        for x in history:out=step(out,x,1)
        return out
    # Derive two true entry circles by different ciphertext prefixes, then
    # read at equally displaced physical slots in both.
    trials=0
    for _ in range(100):
        x=rng.choices(range(n),k=18);y=rng.choices(range(n),k=22)
        s=drive(x);t=drive(y);offset=rng.randrange(n)
        slots=rng.sample(range(n),14)
        f={s[i]:t[(i+offset)%n] for i in slots}
        A=set(f);B=set(f.values())
        left=orbit(proj(root,A),[v for v in x if v in A],1)
        right=orbit(proj(root,B),[v for v in y if v in B],1)
        left={anchor(tuple(f[v] for v in w),min(B)) for w in left}
        actual=anchor(proj(t,B),min(B))
        assert actual in left&right
        # Every admissible final circle can likewise be pulled back.
        assert anchor(proj(root,B),min(B)) in orbit(actual,[v for v in reversed(y) if v in B],-1)
        trials+=1
    return trials
if __name__=='__main__':
    out=summaries()
    for k,s in out.items():print(k,s['exact_untouched'],float(Fraction(s['exact_untouched'])),float(Fraction(s['full_upper'])))
    (HERE/'base.json').write_text(json.dumps(dict(observed=out,control_seed=1031,control_trials=planted(),corpus_sha256=hashlib.sha256((ROOT/'data/corpus.json').read_bytes()).hexdigest(),coordinates='zero-based, header-inclusive, half-open'),indent=2))
