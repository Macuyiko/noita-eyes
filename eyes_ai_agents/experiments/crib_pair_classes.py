"""Class-pair implications for the pre-exposed literal E3 reading, without named classes."""
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random

import numpy as np
from allomorph_guarded import guarded
from allomorph_transcribing import QUOTE, passes

HERE=Path(__file__).resolve().parent


def scan(text, row, assignments):
    alphabet=sorted(set(text))
    ids=np.array([alphabet.index(c) for c in text])
    ct=np.array(row)
    pairs=list(combinations(range(len(alphabet)),2))
    results={}
    for name,predicate in [('ordinary',passes),('no_doubles',guarded)]:
        def ok(mapping):
            return bool(predicate(ids,ct,np.asarray(mapping)[ids],83))
        if not ok(range(len(alphabet))):
            results[name]=dict(free_fails=True,forced_different=[],accepted=[],open_same=[],open_different=[])
            continue
        forced=[]
        for a,b in pairs:
            mapping=list(range(len(alphabet)))
            mapping[b]=a
            if not ok(mapping):forced.append((a,b))
        accepted=[i for i,m in enumerate(assignments) if ok(m)]
        must_separate=set(forced)
        open_same=[];open_different=[]
        for a,b in pairs:
            if all(assignments[i][a]!=assignments[i][b] for i in accepted) and (a,b) not in must_separate:open_same.append((a,b))
            if all(assignments[i][a]==assignments[i][b] for i in accepted):open_different.append((a,b))
        as_text=lambda edges:[[alphabet[a],alphabet[b]] for a,b in edges]
        # A passing coarser partition certifies any refinement also passes.
        together={(a,b):sum(1<<j for j,i in enumerate(accepted) if assignments[i][a]==assignments[i][b]) for a,b in pairs}
        compound=[]
        checked=set()
        for edge,other in combinations(pairs,2):
            if edge in must_separate or other in must_separate or together[edge]&together[other]:continue
            groups=[set(edge),set(other)]
            if groups[0]&groups[1]:groups=[groups[0]|groups[1]]
            if any(set(f)<=g for f in forced for g in groups):continue
            partition=tuple(sorted(tuple(sorted(g)) for g in groups))
            if partition in checked:continue
            checked.add(partition)
            mapping=list(range(len(alphabet)))
            for g in partition:
                for v in g:mapping[v]=g[0]
            if not ok(mapping):compound.append([[alphabet[v] for v in g] for g in partition])
        results[name]=dict(compound=compound,forced_different=as_text(forced),open_same=as_text(open_same),open_different=as_text(open_different),accepted=accepted)
    return results


def main():
    source=HERE.parent/'data/corpus.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    row=data['E3']
    text=QUOTE.replace('\n',' ')[41:41+len(row)]
    alphabet=sorted(set(text))
    rng=random.Random(1616)
    assignments=[[0]+[rng.randrange(2) for _ in alphabet[1:]] for _ in range(4096)]
    for label in ('target','rotate','plant'):
        if label=='target': ct=row
        elif label=='rotate':ct=row[len(row)//2:]+row[:len(row)//2]
        else:
            n=len(alphabet)
            moves=[]
            for g in range(2):
                heads=[j for j,x in enumerate(assignments[0]) if x==g]
                mapping=dict(zip(heads,rng.sample(range(n,83),len(heads))))
                pool=iter(rng.sample(sorted(set(range(83))-set(mapping.values())),83-len(heads)))
                moves.append([mapping[i] if i in mapping else next(pool) for i in range(83)])
            root=rng.sample(range(83),83)
            deck=root.copy();ct=[]
            for ch in text:
                h=alphabet.index(ch);ct.append(deck[h]);move=moves[assignments[0][h]]
                nxt=deck.copy()
                for i,j in enumerate(move):nxt[j]=deck[i]
                deck=nxt
        if label=='target':out={}
        out[label]=scan(text,ct,assignments)
        if label=='plant':assert 0 in out[label]['no_doubles']['accepted']
        for k,r in out[label].items():
            print(label,k,len(r['accepted']),r['forced_different'],len(r['open_same']),len(r['open_different']),flush=True)
    certificate=[(i,text[i:i+5],row[i],row[i+4]) for i in (81,89)]
    assert certificate==[(81,"real ",30,30),(89,"ret? ",13,46)]
    files=[source,Path(__file__),HERE/'allomorph_guarded.py',HERE/'allomorph_transcribing.py',HERE/'naugam_transcribing_scan.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(certificate=certificate,alphabet=alphabet,source_offset=41,E3_raw=[0,len(row)],class_masks=[''.join(map(str,m)) for m in assignments],results=out,plant_key_hash=hashlib.sha256(json.dumps([root,moves]).encode()).hexdigest(),hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()



