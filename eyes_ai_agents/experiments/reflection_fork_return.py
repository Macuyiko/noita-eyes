"""Two reflections, no doubles and compulsory reunion after a fork and shared eye."""
import hashlib
import itertools
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent

def valid(layout,n):
    for x,c in layout.items():
        if not c:
            continue
        if layout.get(((c-1)-x)%n):
            return False
        successor=layout.get((x+1)%n)
        if successor and (c,successor)!=(1,2):
            return False
    return True

def optimum(n):
    # Edges x -> -x, 1-x, x+1 connect only the same or adjacent folded layers.
    states={(): (0,{})}
    last=[]
    for i in range((n+1)//2):
        layer=[0] if i==0 else [i,n-i]
        following={}
        for prev,(score,whole) in states.items():
            for curr in itertools.product(range(3),repeat=len(layer)):
                block=dict(zip(last+layer,prev+curr))
                total=score+sum(bool(v) for v in curr)
                if valid(block,n) and (curr not in following or following[curr][0]<total):
                    following[curr]=total,whole|dict(zip(layer,curr))
        states=following
        last=layer
    score,layout=max(states.values(),key=lambda entry:entry[0])
    assert valid(layout,n)
    return score,layout

def main():
    for n in (3,5,7,9):
        brute=max(sum(bool(c) for c in seq) for seq in itertools.product(range(3),repeat=n)
                  if valid(dict(enumerate(seq)),n))
        assert optimum(n)[0]==brute
    n=83
    size,layout=optimum(n)
    heads=[x for x,c in layout.items() if c]
    def run(word):
        deck=list(range(n)); out=[]
        for h in word:
            out.append(deck[h])
            deck=[deck[(layout[h]-1-x)%n] for x in range(n)]
        return out,deck
    # Test every second-head pair following different first reflections.
    a0=next(h for h in heads if layout[h]==1)
    b0=next(h for h in heads if layout[h]==2)
    arms=[[run([first,h]) for h in heads] for first in (a0,b0)]
    shared=0
    for (u,du),(v,dv) in itertools.product(*arms):
        if u[1]==v[1]:
            shared+=1
            assert du==dv==list(range(n))
    # Seek the fork where each arm undoes its own first reflection.
    source=HERE.parent/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    target=[rows[s][21:24] for s in ('W4','E5')]
    for x in heads:
        if layout[x]!=1 or layout.get((x+1)%n)!=2:
            continue
        for a,b in itertools.product(heads,repeat=2):
            if (layout[a],layout[b])!=(1,2):
                continue
            left=[a,x];right=[b,(x+1)%n]
            u,du=run(left);v,dv=run(right)
            if u[0]==v[0] or u[1]!=v[1] or du!=dv or len(set(u+v))!=3:
                continue
            rest=[h for h in heads if h not in u+v]
            words=[left+[rest[0]],right+[rest[1]]]
            emitted=[run(w)[0] for w in words]
            label=dict(zip(sum(emitted,[]),sum(target,[])))
            assert len(label)==len(set(label.values()))==5
            assert [[label[t] for t in r] for r in emitted]==target
            return dict(size=size,shared_second_outputs=shared,tested_second_pairs=size**2,heads_by_class=[[h for h in heads if layout[h]==c] for c in (1,2)],
                        words=words,emitted=emitted,partial_deck=label,target=target,
                        frame='shared entry to raw [21,24); exposed local fit only',
                        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__))},
                        small_oracles=[3,5,7,9])
    raise ValueError('missing physical fork')

if __name__=='__main__':
    print(json.dumps(main()))

