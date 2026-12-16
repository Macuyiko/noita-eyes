"""Verify the integral proof independently from the search and its polynomial arithmetic."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from eyes import load_corpus
def determinant(a,b,c):
    return sum(a[i]*(b[(i+1)%3]*c[(i+2)%3]-b[(i+2)%3]*c[(i+1)%3]) for i in range(3))
def main():
    r=load_corpus()
    maps=[set(zip(r['E4'][68:102],r['W4'][71:105])),set(zip(r['W1'][29:57],r['E2'][34:62])),set(zip(r['E2'][39:71],r['E2'][74:106]))]
    pr=json.loads((HERE/'integer.json').read_text());assert pr['multiplier']==1
    paths={pr['root']:[]}
    for a,s,b in pr['tree']:
        k=s//2;back=s%2;assert ((b,a) if back else (a,b)) in maps[k]
        assert b not in paths
        paths[b]=paths[a]+[(k,-1 if back else 1)]
    assert len(paths)==60
    def evalword(word,delta):
        # Read backwards. A translation is multiplied by the linear part of
        # every later letter and by its own inverse linear part for inverse steps.
        coeff=Counter();exp=list(delta)
        for g,d in reversed(word):
            if d<0:exp[g]-=1
            coeff[(g,*exp)]+=d
            if d>0:exp[g]+=1
        return coeff
    def inverse(word):return [(k,-d) for k,d in reversed(word)]
    loops=[]
    for k,m in enumerate(maps):
        for a,b in sorted(m):
            if a in paths:
                word=paths[a]+[(k,1)]+inverse(paths[b])
                exp=tuple(sum(d for g,d in word if g==h) for h in range(3))
                if any(exp):loops.append(((a,k,b),exp))
    triplet=next(t for t in combinations(loops,3) if abs(determinant(*(x[1] for x in t)))==1)
    for k,cert in enumerate(pr['certificates']):
        total=Counter()
        for (a,g,b),delta,c in cert:
            assert (a,b) in maps[g]
            for word,sign in [(paths[a]+[(g,1)],1),(paths[b],-1)]:
                for m,z in evalword(word,delta).items():total[m]+=c*sign*z
        assert {m:c for m,c in total.items() if c}=={(k,0,0,0):1}
    w=json.loads((HERE/'seven_witness.json').read_text())
    ch=w['chart'];assert len(set(ch))==83
    def apply(x,k):
        y=x^w['masks'][k];return sum(((y>>i)&1)<<j for i,j in enumerate(w['moves'][k]))
    partial=[*maps[:2],set(zip(r['E2'][54:61],r['E2'][89:96]))]
    for k,m in enumerate(partial):
        assert len({apply(x,k) for x in range(256)})==256
        assert all(apply(ch[a],k)==ch[b] for a,b in m)
    assert all(p[q[i]]==q[p[i]] for p,q in combinations(w['moves'],2) for i in range(8))
    assert any(apply(ch[a],k) not in ch for k in range(3) for a in range(83))
    sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
    out=dict(component_size=len(paths),loop_edges_and_exponents=triplet,determinant=determinant(*(x[1] for x in triplet)),
             signed_terms=[len(c) for c in pr['certificates']],witness_distinct_edges=[len(m) for m in partial],
             corpus_sha256=sha(ROOT/'data/corpus.json'),coordinates='zero-based header-inclusive half-open',
             hashes={p.name:sha(p) for p in sorted(HERE.iterdir()) if p.suffix in ('.py','.json') and p.name not in ('audit.json','registration.json')})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in out.items() if k!='hashes'})
if __name__=='__main__':main()
