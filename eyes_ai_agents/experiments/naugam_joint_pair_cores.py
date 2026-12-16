"""Smallest subsets of emitted labels exposing a physical prefix failure for one fixed root."""
from itertools import combinations
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json

def possible(deck,word,marked):
    ids={c:i for i,c in enumerate(marked)}
    @lru_cache(None)
    def visit(t,pos):
        if t==len(word):return True
        c=word[t]
        if c in ids:
            h=pos[ids[c]]
            choices=[h] if h<41 else []
        else:
            legal=set(range(41))-set(pos)
            partners={(p-33)%83 for p in pos}
            choices=list(legal&partners)+list(legal-partners)[:1]
        for h in choices:
            j=(h+33)%83
            after=tuple(((j if p==h else h if p==j else p)+8)%83 for p in pos)
            if visit(t+1,after):return True
        return False
    return visit(0,tuple(deck.index(c) for c in marked))

if __name__=="__main__":
    folder=Path(__file__).parent
    files=[folder/"naugam_joint_pair_witness.json",folder.parent/"data/corpus.json",Path(__file__)]
    key,corpus=[json.loads(p.read_bytes()) for p in files[:2]]
    result={}
    for (n,row),end in zip(corpus["full"].items(),key["first_failure_raw"]):
        word=row[1:end+1]
        assert possible(key["physical_deck"],word[:-1],tuple(sorted(set(word))))
        for k in range(1,len(set(word))+1):
            cores=[m for m in combinations(sorted(set(word)),k) if not possible(key["physical_deck"],word,m)]
            if cores:break
        assert cores and k>=3
        result[n]=dict(end_inclusive=end,k=k,cores=cores)
    print({n:(v["k"],v["cores"][0]) for n,v in result.items()})
    Path(__file__).with_suffix(".json").write_text(json.dumps(dict(results=result,coordinates="Per-panel raw[1,end_inclusive+1) for the frozen projection witness. Minimum among labels emitted in this prefix, other labels anonymous.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=2))
