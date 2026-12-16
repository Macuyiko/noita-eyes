"""Common cycles of all position shuffles, tested against the two within-panel copies."""
from itertools import permutations
from pathlib import Path
import hashlib
import json
import random

HERE=Path(__file__).resolve().parent


def protected(rows,lag):
    n=len(rows[0]);active=set(range(n));out=set()
    while active:
        i=min(active);cycle=[]
        while i in active:
            active.remove(i);cycle.append(i);i=rows[0][i]
        if lag%len(cycle)==0 and all(row[x]==rows[0][x] for x in cycle for row in rows):
            out.update(cycle)
    return out


def moved(row,a,b,length):
    return {v for x,y in zip(row[a:a+length],row[b:b+length]) if x!=y for v in (x,y)}


def admissible(n,w,e,forbidden_w,forbidden_e):
    sw=set(range(n))-forbidden_w;se=set(range(n))-forbidden_e
    return (len(w)<=len(sw) and len(e)<=len(se) and len(w|e)<=len(sw|se)
            and len(w&e)<=len(sw&se))


def controls():
    rng=random.Random(1622);hashes=[]
    for trial in range(64):
        n=83;root=rng.sample(range(n),n)
        # Many shared five-cycles plus an active set whose size varies.
        base=list(range(n));order=rng.sample(range(n),n)
        for k in range(0,80,5):
            cycle=order[k:k+5]
            for a,b in zip(cycle,cycle[1:]+cycle[:1]):base[a]=b
        rows=[base.copy() for _ in range(3)]
        for row in rows[1:]:
            for _ in range(1+trial%9):
                a,b=rng.sample(range(n),2);row[a],row[b]=row[b],row[a]
        heads=rng.sample(range(n),30);classes=rng.choices(range(3),k=30)
        shared=rng.choices(range(30),k=23);moves=[]
        for shift in (30,35):
            start=rng.randrange(30)
            text=rng.choices(range(30),k=start)+shared+rng.choices(range(30),k=shift-23)+shared
            deck=root.copy();out=[]
            for h in text:
                out.append(deck[heads[h]])
                row=rows[classes[h]];nxt=deck.copy()
                for x,y in enumerate(row):nxt[y]=deck[x]
                deck=nxt
            changed=moved(out,start,start+shift,23)
            safe=protected(rows,shift)
            assert not (changed & {root[i] for i in safe})
            moves.append((changed,safe))
        assert admissible(n,moves[0][0],moves[1][0],moves[0][1],moves[1][1])
        hashes.append(hashlib.sha256(json.dumps([root,rows,heads,classes,shared]).encode()).hexdigest())
    # Check that the four inequalities exactly describe the projected assignment.
    n=6
    for _ in range(120):
        w,e,p,q=[{i for i in range(n) if rng.randrange(2)} for _ in range(4)]
        actual=any(all(key[i] not in p for i in w) and all(key[i] not in q for i in e) for key in permutations(range(n)))
        assert admissible(n,w,e,p,q)==actual
    return hashes


def main():
    source=HERE.parent/'data/corpus.json'
    full=json.loads(source.read_bytes())['full'];assert sum(map(len,full.values()))==1036
    w=moved(full['W1'],34,64,23);e=moved(full['E2'],39,74,23)
    assert (len(w),len(e),len(w|e),len(w&e))==(33,35,57,11)
    out=dict(west=sorted(w),east=sorted(e),union=sorted(w|e),intersection=sorted(w&e),
             raw='W1[34:57),[64:87); E2[39:62),[74:97)',controls=controls(),
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))

if __name__=='__main__':main()
