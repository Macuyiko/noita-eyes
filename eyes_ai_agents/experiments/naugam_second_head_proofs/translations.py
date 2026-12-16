"""Compute all covering read-window translations; never treat a capped branch as impossible."""
from pathlib import Path
import hashlib
import json
import random
from check import HERE,ROOT,BASE,clauses,digest,load
def replay(deck,words,K):
    outputs=[]
    for word in words:
        state=deck.copy()
        out=[]
        for h in word:
            assert 0<=h<K
            out.append(state[h])
            j=(h+33)%83
            state[h],state[j]=state[j],state[h]
            state=state[-8:]+state[:-8]
        outputs.append(out)
    return outputs
def main():
    meta=load(BASE/'actual_schema.json')
    base=(HERE/'base/payload').read_bytes()
    audit=load(HERE/'audit.json')
    banned={41:set(map(int,audit['accepted']))}
    for K in (39,40):
        folder=HERE/f'window{K}'
        plan=load(folder/'plan.json')
        frozen=set(map(int,plan['wider_certificates']))
        assert frozen<=banned[41]
        wanted=[q for q in range(K) if set(range(q,q+42-K)).isdisjoint(frozen)]
        assert wanted==plan['candidates']
        cases=load(folder/'result.json')
        assert [r['q'] for r in cases]==wanted
        banned[K]=set()
        for r in cases:
            q=r['q']
            original=list(clauses(HERE/f'q{q}.units'))
            extra=list(clauses(folder/f'q{q}.units'))
            assert extra[:16]==original and extra[16:]==[(-head,) for hs in meta['heads'] for head in hs[K:]]
            header=(folder/f'q{q}.header').read_bytes()
            assert header==f'p cnf 702982 {3372038+len(extra)}\n'.encode()
            h=hashlib.sha256(header);h.update(base);h.update((folder/f'q{q}.units').read_bytes())
            assert h.hexdigest()==r['cnf_sha256']
            if r['verified']:
                assert r['rc']==20 and r['proof_sha256']==digest(folder/f'q{q}.lrat') and (folder/f'q{q}.log').read_text().count('s VERIFIED')==2
                banned[K].add(q)
    possible={}
    certificates={}
    for k in range(1,42):
        left=[]
        support={}
        for q in range(k):
            cert=next(((L,q+t) for L,rejected in banned.items() if L>=k for t in range(L-k+1) if q+t in rejected),None)
            if cert is None:
                left.append(q)
            else:
                support[q]=cert
        possible[k]=left
        certificates[k]=support
    # Physical translation oracle: independently encrypt the same nine source words for each
    # shift that fits a 41-slot window. Positions and the root change, card outputs stay fixed.
    rng=random.Random(1012)
    deck=list(range(83));rng.shuffle(deck)
    lengths=[len(r) for r in meta['rows']]
    translated=0
    for k in range(1,42):
        words=[[rng.randrange(k) for _ in range(n)] for n in lengths]
        ref=replay(deck,words,k)
        for t in range(42-k):
            key=[None]*83
            for i,v in enumerate(deck):
                key[(i+t)%83]=v
            shifted=[[h+t for h in w] for w in words]
            assert replay(key,shifted,41)==ref
            translated+=1
    out=dict(survivors=possible,exclusion_certificate=certificates,banned={k:sorted(v) for k,v in banned.items()},translated_controls=translated,
             hashes={str(f.relative_to(HERE)):digest(f) for f in [HERE/'audit.json',HERE/'window.py',Path(__file__),*[HERE/f'window{k}'/f for k in (39,40) for f in ('plan.json','result.json')]]})
    (HERE/'translations.json').write_text(json.dumps(out,indent=2))
    print({k:possible[k] for k in range(35,42)})
if __name__=='__main__':main()
