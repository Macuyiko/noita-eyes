"""Physical local Naugam replays for the aligned E4/E5 overlap."""
import hashlib
from itertools import combinations,permutations
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def tracks(text,width):
    chars=sorted(set(text))
    for positions in permutations(range(width),len(chars)):
        slots=dict(zip(chars,positions))
        heads=[]
        for c in text:
            h=slots[c]
            if h+1>=width:break
            heads.append(h)
            for a in chars:
                if slots[a]==h+1:
                    slots[a]=h
                    break
            slots[c]=h+1
        else:
            yield tuple(heads),dict(zip(chars,positions))


def components(pairs):
    groups=[]
    for x,y in pairs:
        s={(0,x),(1,y)}
        for g in groups[:]:
            if g&s:
                s|=g
                groups.remove(g)
        groups.append(s)
    return groups


def fill(assign):
    deck=[None]*83
    for c,i in assign.items():
        assert deck[i] is None
        deck[i]=c
    it=iter(sorted(set(range(83))-set(assign)))
    return [next(it) if c is None else c for c in deck]


def decode(deck,text,s):
    d=deck.copy();seq=[]
    for c in text:
        h=d.index(c);seq.append(h);k=(h+1)%83
        d[h],d[k]=d[k],d[h]
        d=d[-s:]+d[:-s] if s else d
    return seq


def build(pairs):
    groups=components(pairs)
    special=set.union(*(g for g in groups if len(g)>2))
    cells=[i for i,(x,y) in enumerate(pairs) if (0,x) in special]
    left,right=zip(*(pairs[i] for i in cells))
    for width in range(max(len(set(left)),len(set(right)))+1,12):
        a=list(tracks(left,width))
        b=list(tracks(right,width))
        for dropped in combinations(range(len(cells)),2):
            keep=[i for i in range(len(cells)) if i not in dropped]
            lookup={tuple(h[i] for i in keep):slots for h,slots in a}
            for h,slots in b:
                key=tuple(h[i] for i in keep)
                if key in lookup:
                    init=[lookup[key].copy(),slots.copy()]
                    offset=width
                    for group in groups:
                        if len(group)!=2:continue
                        (_,x),(_,y)=sorted(group)
                        init[0][x]=init[1][y]=offset
                        offset+=1+pairs.count((x,y))
                    assert offset<=83
                    decks=list(map(fill,init))
                    return decks,width,cells
    raise ValueError('no two-edit lane construction')


def run():
    src=ROOT/'data/corpus.json'
    prev=Path(__file__).with_name('overlap_edit_cost.json')
    data=json.loads(src.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    a,b=data['E4'][57:98],data['E5'][58:99]
    prior=json.loads(prev.read_bytes())
    assert [int(i) for i,w in prior['target'].items() if len(w)<=2]==[67]
    # y=54 is the B read. z=Q^-1(73) is the pre-fork partner of
    # the A read 26, since the post-fork map sends 26 to 73.
    # Unequal swaps with different heads and a common nonzero offset on
    # the 83-cycle move both reads. In particular Q must move 54 and 73.
    assert (a[10],b[10])==(26,54) and (a[33],b[33])==(26,73)
    assert all(not {'54','73'}<=set(q) for q in prior['allowed_at_67'])
    decks,width,cells=build(list(zip(a,b)))
    summaries=[]
    for s in range(83):
        words=[decode(d,t,s) for d,t in zip(decks,(a,b))]
        diff=[i+57 for i,(x,y) in enumerate(zip(*words)) if x!=y]
        assert len(diff)==2
        heads=sorted(set(words[0]+words[1]))
        guard=all((h+1+s)%83 not in heads for h in heads)
        summaries.append(dict(s=s,heads=heads,guard=guard,edits=diff))
    return dict(decks=decks,nonbijective_cells=[i+57 for i in cells],block_width=width,
                examples=summaries,coords='raw0 E4[57:98) E5[58:99); arbitrary private entry decks; D=1',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prev,Path(__file__))})


if __name__=='__main__':
    r=run()
    print(r['block_width'],r['examples'][0]['edits'],min(len(e['heads']) for e in r['examples']),
          [e['s'] for e in r['examples'] if e['guard']])
    Path(__file__).with_suffix('.json').write_text(json.dumps(r))
