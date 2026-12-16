"""Construct a physical E4/W4/E5 opening for the exceptional header fork."""
import random,hashlib,json
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
rows=json.loads(src.read_bytes())['full']
names=('E4','W4','E5')
K=37
def step(deck,i,D,S):
    new=deck.copy()
    j=(i+D)%83
    new[i],new[j]=new[j],new[i]
    return new[-S:]+new[:-S]
def attempt(seed,D,S,chain):
    rng=random.Random(seed)
    if chain:
        z=rng.randrange(K-2*D)
        heads=[z+D,z+2*D,z]
    else:
        z=rng.randrange(K-D)
        heads=[rng.choice([i for i in range(K) if i not in (z,z+D)]),z+D,z]
    indices=list(range(83))
    decks=[step(indices,i,D,S) for i in heads]
    streams=[[i] for i in heads]
    origin={rows[n][0]:i for i,n in zip(heads,names)}
    for j in range(1,22):
        c=rows[names[0]][j]
        if j<21:
            choices=[i for i in range(K) if decks[0][i]==decks[1][i]==decks[2][i]]
            if c in origin:choices=[i for i in choices if decks[0][i]==origin[c]]
            else:choices=[i for i in choices if decks[0][i] not in origin.values()]
            if not choices:return
            head=rng.choice(choices)
            chosen=[head]*3
            origin[c]=decks[0][head]
        else:
            chosen=[deck.index(origin[rows[n][j]]) for deck,n in zip(decks,names)]
            if max(chosen)>=K or chosen[0]!=chosen[2] or chosen[1]==chosen[0]:return
        for st,i in zip(streams,chosen):st.append(i)
        decks=[step(deck,i,D,S) for deck,i in zip(decks,chosen)]
    remaining=iter(sorted(set(range(83))-set(origin)))
    inverse={i:c for c,i in origin.items()}
    root=[inverse[i] if i in inverse else next(remaining) for i in indices]
    for n,word in zip(names,streams):
        deck=root.copy()
        for c,i in zip(rows[n][:22],word,strict=True):
            assert deck[i]==c
            deck=step(deck,i,D,S)
    return dict(seed=seed,root=root,streams=dict(zip(names,streams)))
cases=[]
for D,S,chain in [(33,8,False),(8,35,True)]:
    for seed in range(100000):
        witness=attempt(seed,D,S,chain)
        if witness:break
    print(D,S,seed,bool(witness))
    cases.append(dict(D=D,S=S,K=K,witness=witness))
(here/'naugam_header_fork_deck.json').write_text(json.dumps(dict(cases=cases,coords='full raw0 all three raw[0:22); fitted; shared root',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,Path(__file__))})))
