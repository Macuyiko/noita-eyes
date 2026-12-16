"""Exact one-cell continuation support for a frozen one-trigger tape, with free unseen cards."""
from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json';source=here/'triple_binary_one_trigger.json'
rows=json.loads(src.read_bytes())['full'];key=json.loads(source.read_bytes())['key']
swap={int(a):b for a,b in key['swap_map'].items()}
rare,=key['B_heads'];allowed=set(key['allowed'])
def forward(deck,h):
    deck=deck.copy()
    if h==rare:
        for a,b in swap.items():
            if a<b:deck[a],deck[b]=deck[b],deck[a]
    return deck[-1:]+deck[:-1]
def back(deck,c):
    h=(deck.index(c)-1)%83
    if h not in allowed:return None
    prior=deck[1:]+deck[:1]
    if h==rare:
        for a,b in swap.items():
            if a<b:prior[a],prior[b]=prior[b],prior[a]
    assert prior[h]==c and forward(prior,h)==deck
    return prior
assert rare not in swap and all((h+1)%83 not in allowed for h in allowed)
res={}
for idx,(n,a,b) in enumerate([('E4',57,102),('W4',59,105),('E5',58,103)]):
    labels=key['roots'][idx];slots=list(range(83));pinned={}
    for c,h in zip(rows[n][a:b],key['heads'][idx],strict=True):
        assert labels[slots[h]]==c
        assert pinned.setdefault(slots[h],c)==c
        slots=forward(slots,h)
    free=set(range(83))-set(pinned)
    sides=[{(h+1)%83 for h in allowed},{slots[h] for h in allowed}]
    def support(ix):
        return {pinned[i] for i in ix-free}|((set(range(83))-set(pinned.values())) if ix&free else set())
    prev,nxt=rows[n][a-1],rows[n][b]
    le,ri=map(support,sides)
    lslots=[i for i in sides[0] if pinned.get(i,prev)==prev and (i not in free or prev not in pinned.values())]
    rslots=[i for i in sides[1] if pinned.get(i,nxt)==nxt and (i not in free or nxt not in pinned.values())]
    joint=any((i==j)==(prev==nxt) for i in lslots for j in rslots)
    enddeck=[labels[i] for i in slots]
    recovered=enddeck
    for c in reversed(rows[n][a:b]):recovered=back(recovered,c)
    assert recovered==labels
    res[n]=dict(before=prev,after=nxt,left_possible=prev in le,right_possible=nxt in ri,joint=joint,
        pinned=len(pinned),allowed_left=len(le),allowed_right=len(ri),drawn_left=back(labels,prev) is not None,drawn_right=enddeck.index(nxt) in allowed)
print(res)
(here/'triple_binary_transfer.json').write_text(json.dumps(dict(results=res,coords='raw0 immediate cells outside each fitted window, previously exposed',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,source,Path(__file__))})))
