"""Enumerate single transitive coordinate blocks for three commuting permutations."""
from pathlib import Path
from itertools import combinations
import sys, random, hashlib, json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'experiments/eyes_bit_wiring'))
from fit import getmaps,graph

def blocks(n):
    for a in range(1,n+1):
        for b in range(1,n//a+1):
            if n%(a*b):continue
            c=n//(a*b)
            for u in range(a):
                for v in range(a):
                    for w in range(b):
                        def encode(i,j,k):
                            carry,k=divmod(k,c)
                            j+=carry*w;i+=carry*v
                            carry,j=divmod(j,b)
                            return (i+carry*u)%a+a*(j+b*k)
                        moves=[[] for _ in range(3)]
                        for t in range(n):
                            i,j,k=t%a,t//a%b,t//(a*b)
                            for h,xyz in enumerate([(i+1,j,k),(i,j+1,k),(i,j,k+1)]):
                                moves[h].append(encode(*xyz))
                        yield (a,b,c,u,v,w),moves

def reduce_row(x,basis):
    for i in sorted(basis,reverse=True):
        if x>>i&1:x^=basis[i]
    return x

def projections(comp,maps,moves):
    n=len(moves[0]);nodes,tree,_=comp
    inverse=[[p.index(i) for i in range(n)] for p in moves]
    # Mask variables indexed by source coordinate. Root can be translated to zero.
    def step(x,k):
        gen,back=divmod(k,2)
        if back:return [x[moves[gen][i]] ^ (1<<(gen*n+i)) for i in range(n)]
        return [x[i] ^ (1<<(gen*n+i)) for i in inverse[gen]]
    labels={nodes[0]:[0]*n}
    for a,k,b in tree:labels[b]=step(labels[a],k)
    basis={}
    for k,m in enumerate(maps):
        for a,b in m:
            if a not in labels:continue
            for x,y in zip(step(labels[a],2*k),labels[b]):
                e=x^y
                while e:
                    i=e.bit_length()-1
                    if i not in basis:
                        basis[i]=e
                        break
                    e^=basis[i]
    return {a:tuple(reduce_row(e,basis) for e in labels[a]) for a in sorted(nodes)},3*n-len(basis)

def scan(maps,limit):
    comp=graph(maps)[0]
    pairs=list(combinations(sorted(comp[0]),2))
    common=set(pairs)
    summary=[]
    for n in range(1,limit+1):
        types=0;local=set(pairs);fewest=len(pairs);full=0
        for params,moves in blocks(n):
            labels,dim=projections(comp,maps,moves)
            forced={p for p in pairs if labels[p[0]]==labels[p[1]]}
            local.intersection_update(forced)
            fewest=min(fewest,len(forced));full+=not forced;types+=1
        common.intersection_update(local)
        summary.append(dict(n=n,types=types,minimum_forced=fewest,without_forced_pair=full,common_count=len(common),example=sorted(common)[:3]))
    return summary,sorted(common)

def control():
    rng=random.Random(1028);n=7
    params,moves=next((k,p) for k,p in blocks(n) if k==(7,1,1,2,4,0))
    masks=[rng.randrange(1<<n) for _ in range(3)]
    def apply(x,k):
        return sum((((x^masks[k])>>i)&1)<<j for i,j in enumerate(moves[k]))
    orbit=[0]
    for x in orbit:
        for k in range(3):
            y=apply(x,k)
            if y not in orbit:orbit.append(y)
    picked=orbit[:min(60,len(orbit))]
    maps=[[(x,apply(x,k)) for x in picked if apply(x,k) in picked] for k in range(3)]
    comp=graph(maps)[0]
    labels,dim=projections(comp,maps,moves)
    assert len(comp[0])==60 and len(set(labels.values()))==60
    # Recover every planted code up to root translation using reduced free variables.
    root=comp[0][0]
    corrected=[m ^ root ^ sum(((root>>j)&1)<<i for i,j in enumerate(p)) for m,p in zip(masks,moves)]
    mask=sum(v<<(k*n) for k,v in enumerate(corrected))
    for x,forms in labels.items():
        assert sum(((f&mask).bit_count()%2)<<i for i,f in enumerate(forms))==x^root
    return dict(n=n,params=params,masks=masks,edges=maps,root=root,dimension=dim)

def main():
    maps=getmaps()
    ctl=control()
    cases={}
    for tag,ms in [('H3_H5_H1',maps),('seven',[*maps[:2],[]])]:
        if tag=='seven':
            from eyes import load_corpus
            row=load_corpus()['E2']
            ms[-1]=list(zip(row[54:61],row[89:96]))
        summary,common=scan(ms,9)
        cases[tag]=dict(summary=summary,common=common)
        print(tag,[(s['n'],s['minimum_forced'],s['common_count']) for s in summary])
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    out=dict(cases=cases,control=ctl,coordinates='zero-based header-inclusive half-open',corpus_sha256=sha(ROOT/'data/corpus.json'),source_sha256=sha(Path(__file__)),maps_sha256=sha(ROOT/'experiments/eyes_bit_wiring/fit.py'))
    (HERE/'result.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':main()
