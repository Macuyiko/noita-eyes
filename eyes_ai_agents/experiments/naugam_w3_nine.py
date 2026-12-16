"""Exact simultaneous replay on the W3 three-sighting fragment."""
import json
from pathlib import Path
from hashlib import sha256

def solve(word,k):
    n=len(word)
    def advance(p,h):
        return ((h+30 if p==h else h if p==(h+30)%83 else p)+11)%83
    viable=set(range(83));layers=[]
    for label in reversed(word):
        step={p:[h for h in range(k) if (p==h)==(label==word[0]) and advance(p,h) in viable] for p in range(83)}
        viable={p for p,v in step.items() if v}
        layers.append(step)
    nodes=[0]*(n+1)
    def visit(t,p,deck,reads,heads):
        nodes[t]+=1
        if t==n:return heads,reads
        for h in layers[n-1-t][p]:
            value=deck[h]
            if any((value==old)!=(word[t]==word[i]) for i,old in enumerate(reads)):
                continue
            updated=deck.copy();j=(h+30)%83
            updated[h],updated[j]=updated[j],updated[h]
            found=visit(t+1,advance(p,h),updated[-11:]+updated[:-11],reads+[value],heads+[h])
            if found:return found
    for p in sorted(viable):
        ans=visit(0,p,list(range(83)),[],[])
        if ans:return dict(witness=ans,nodes=nodes)
    return dict(witness=None,nodes=nodes)

if __name__=='__main__':
    here=Path(__file__).parent
    corpus=here.parent/'data/corpus.json'
    w=json.loads(corpus.read_bytes())['full']['W3'][88:97]
    results={}
    for k in range(28,42):
        r=solve(w,k);results[k]=r
        print(k,r,flush=True)
        if r['witness']:break
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,word=w,coords='W3 raw[88:97), any independent entry permutation; width below 28 also covered by inclusion',hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__))}),indent=1))
