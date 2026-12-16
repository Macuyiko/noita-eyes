"""Intersect the full-body invariant with N1399 and known class-C read runs."""
import itertools
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from reserve_fork import ROOT, compatible, continuation_fit, sibling_reads, layouts, timed_relations, solve
from refrain_isomorph import NAMES
import hashlib
import json


def cycle_screen(words, ct, shapes):
    prefix=words[0][:24]
    anchors={x:(t,ct[0][t]) for t,x in enumerate(prefix)}
    events=[(t,x,ct[0][t]) for t,x in enumerate(prefix)]
    negatives=[]
    for panel,(word,row) in enumerate(zip(words,ct)):
        for known,indices in itertools.groupby(range(len(word)),key=lambda i:word[i] in anchors):
            if not known:
                continue
            for i,j in combinations(indices,2):
                if row[i]==row[j]:
                    t,c=anchors[word[i]]
                    events.append((t+j-i,word[j],c))
                else:
                    negatives.append((word[i],word[j],(j-i)%43))
    parts=timed_relations(events,43)
    if parts is None:
        return 'inconsistent equalities'
    for shifts,_,_ in parts:
        if any(x in shifts and y in shifts and (shifts[y]-shifts[x])%43==d for x,y,d in negatives):
            return 'forced ciphertext repeat'
    if not any(solve(parts,chart,20,23) is not None for _,_,chart in shapes):
        return 'no opening layout'
    return 'open'


def physical_controls(shapes):
    import random
    rng=random.Random(1400)
    for _,cycle,chart in rng.sample(shapes,12):
        heads=[i for i in range(43) if chart>>i&1]
        labels=heads+rng.sample([i for i in range(43) if i not in heads],3)
        trace=[rng.choice([i for i in labels if (i+t)%43 in heads]) for t in range(24)]
        prefix=''.join(chr(65+(i+t)%43) for t,i in enumerate(trace))
        rows=[]
        ciphertext=[]
        for _ in range(3):
            # Initial charts agree on the 23 labels used by the opening.
            deck=list(range(43))
            others=[i for i in range(43) if i not in labels]
            for i,j in zip(others,rng.sample(others,len(others))):
                deck[i]=j
            pt=prefix+''.join(chr(65+rng.choice(heads)) for _ in range(88))
            rows.append(pt)
            ciphertext.append([deck[(ord(x)-65-t)%43] for t,x in enumerate(pt)])
        assert cycle_screen(rows,ciphertext,shapes)=='open'


def main():
    deps=[ROOT/'experiments'/f for f in ('refrain_isomorph.json','reserve_fork.json','reserve_fork.py','reserve_phrase.py','rotating_reserve_opening.py')]
    cp=ROOT/'data/corpus.json'
    deps.extend([cp,Path(__file__).resolve()])
    full=json.loads(cp.read_text())['full']
    ct=[full[n][1:] for n in NAMES]
    results={}
    census=json.loads(deps[0].read_text())['results']
    earlier=json.loads(deps[1].read_text())['results']
    shapes=list(layouts(20,23))
    physical_controls(shapes)
    for mode,r in census.items():
        p=ROOT/'experiments/lumikki_rank_source'/(mode+'.normalized.txt')
        deps.append(p)
        text=p.read_text(encoding='utf8')
        out=[]
        for word,v in earlier[mode]['fits'].items():
            if not v['synced']:
                continue
            for triple in r['target']['survivors'].get(word,[]):
                rows=[text[i:i+len(c)] for i,c in zip(triple,ct)]
                heads=[k for k in range(3) if compatible([s[:49] for s in rows],ct,k) and sibling_reads(rows,ct,k)]
                if heads and continuation_fit(rows,ct,shapes):
                    out.append(dict(word=word,starts=triple,singletons=heads,result=cycle_screen(rows,ct,shapes)))
        results[mode]=out
    print(ascii(results))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,coords='zero-based source offsets; raw[1:end) ciphertext',hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in deps})))


if __name__=='__main__':
    main()
