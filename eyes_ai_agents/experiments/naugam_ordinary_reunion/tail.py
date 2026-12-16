"""Complete root-slot assignments for the reunion with first 37 input positions frozen."""
import json
import hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def transition(slots,h):
    nxt=slots.copy()
    j=(h+33)%83
    nxt[j],nxt[h]=nxt[h],nxt[j]
    return nxt[-8:]+nxt[:-8]
def probe(rows,words,stop):
    loc={}
    states=[]
    for row,word in zip(rows,words):
        slots=list(range(83))
        for c,h in zip(row[:stop],word[:stop],strict=True):
            if loc.setdefault(c,slots[h])!=slots[h]:
                return None
            slots=transition(slots,h)
        states.append(slots)
    if len(set(loc.values()))!=len(loc):
        return None
    from collections import Counter
    hist=Counter()
    examples={}
    def go(t,states,locations,mask):
        if t==50:
            hist[mask]+=1
            if mask not in examples:
                deck=[None]*83
                for c,s in locations.items():
                    deck[s]=c
                rest=iter(sorted(set(range(83))-locations.keys()))
                examples[mask]=[next(rest) if c is None else c for c in deck]
            return
        c=rows[0][t]
        assert c==rows[1][t]
        origins=[locations[c]] if c in locations else set(range(83))-set(locations.values())
        for pos in sorted(origins):
            h=[s.index(pos) for s in states]
            if max(h)>=41:
                continue
            delta=(1<<(t-stop)) if h[0]!=h[1] else 0
            go(t+1,[transition(s,k) for s,k in zip(states,h)],locations|{c:pos},mask|delta)
    go(stop,states,loc,0)
    return dict(initial_bindings=len(loc),counts=dict(hist),examples=examples)
def main():
    full=json.loads((ROOT/'data/corpus.json').read_text())['full']
    rows=[full[n][:50] for n in ('E1','W1')]
    fit=json.loads((HERE/'actual.json').read_text())
    data=probe(rows,fit['inputs'],37)
    print(data['initial_bindings'],data['counts'])
    (HERE/'tail.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':
    main()

