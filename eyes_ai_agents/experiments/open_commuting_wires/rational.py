from integer import *
from flint import fmpq_mat
from math import gcd
def rational(ms,prime,r,seed=0):
    root,tree,eq=eqs(ms)
    ids={};piv={};kept=[];ops=[]
    def pack(x):return {ids.setdefault(t,len(ids)):c%prime for t,c in sorted(x.items()) if c%prime}
    goals=[pack({(k,0,0,0):1}) for k in range(3)]
    def reduce(x):
        while x:
            i=max(x)
            if i not in piv:break
            row=piv[i];scale=-x[i]
            for t,c in row.items():
                d=(x.get(t,0)+scale*c)%prime
                if d:x[t]=d
                else:x.pop(t,None)
        return x
    import random
    rng=random.Random(seed)
    shifts=list(product(range(-r,r+1),repeat=3));rng.shuffle(shifts)
    shifts.sort(key=lambda d:sum(map(abs,d)))
    for delta in shifts:
        local=eq.copy();rng.shuffle(local)
        for edge,e in local:
            orig=translated(e,delta);x=reduce(pack(orig))
            if x:
                i=max(x);s=pow(x[i],-1,prime)
                piv[i]={t:c*s%prime for t,c in x.items()}
                kept.append(orig);ops.append((edge,delta))
        if all(not reduce(g.copy()) for g in goals):break
    inv={v:k for k,v in ids.items()}
    keys=[inv[i] for i in piv]
    mat=fmpq_mat([[row.get(t,0) for row in kept] for t in keys])
    rhs=fmpq_mat([[int(t==(j,0,0,0)) for j in range(3)] for t in keys])
    solution,den=mat.solve(rhs).numer_denom()
    den=int(den);proof=[]
    for k in range(3):
        poly={};pr={}
        for i,(op,row) in enumerate(zip(ops,kept)):
            c=int(solution[i,k])
            if c:addscaled(poly,row,c);pr[op]=c
        if poly!={(k,0,0,0):den}:return None
        proof.append(pr)
    return den,proof
def egcd(a,b):
    if not b:return a,1,0
    d,s,t=egcd(b,a%b)
    return d,t,s-a//b*t
def main():
    ms=getmaps();d=0;proof=[{} for _ in ms]
    for seed in range(15):
        prime=next((p for p in [2,3,5,7,11,13,17,19,23,29,31] if d%p==0),2)
        ans=rational(ms,prime,2,seed)
        if not ans:continue
        e,w=ans
        g,s,t=egcd(d,e)
        print(seed,prime,d,e,g,flush=True)
        if d==0 or g<d:
            proof=[addscaled({op:s*c for op,c in a.items() if s},b,t) for a,b in zip(proof,w)]
            d=g
        if d==1:break
    if d:
        root,tree,_=eqs(ms)
        (HERE/'integer.json').write_text(json.dumps(dict(root=root,tree=tree,multiplier=d,certificates=[[[*op,c] for op,c in a.items()] for a in proof])))
if __name__=='__main__':main()
