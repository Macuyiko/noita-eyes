"""Minimum for ordinary-only first copy, and a constructive 83-card cross-check."""
import hashlib,json,random
from pathlib import Path
from r3_e2_single_boundary import solve,ROOT,HERE
from r3_e2_repeated_boundary import physical

def main():
    src=ROOT/'data/corpus.json'
    raw=json.loads(src.read_bytes())['full']
    assert sum(map(len,raw.values()))==1036
    word=raw['E2'][39:71]
    clock=None
    for k in range(2,43):
        for s in range(k-1,42):
            clock=solve(word,k,s,None,tied=False)
            if clock:break
        if clock:break
    assert clock['k']==27
    rng=random.Random(143304)
    plants=[]
    for j in (0,8,31):
        n,k,s,q=83,27,35,13
        deck=rng.sample(range(n),n);g=rng.sample(range(n),n)
        z=g.index(q);g[z],g[70]=g[70],g[z]
        w=rng.choices([i for i in range(k) if i!=q],k=35)
        w[j]=q
        heads=w+w[:32]+[q if j==8 else 9]
        ct=physical(n,k,s,q,deck,g,heads)
        # Determine the true label correspondence between the two word starts.
        st=deck.copy()
        for h in w:st=[st[i] for i in g] if h==q else st[s:]+st[:s]
        preimage=deck[st.index(ct[-1])]
        witness=solve(ct[:67],k,s,j,inside=True,probe=(ct[-1],preimage,heads[-1]==q))
        assert witness
        plants.append(dict(j=j,plant_key=hashlib.sha256(bytes(deck+g+[q])).hexdigest(),replay_key=hashlib.sha256(bytes(witness['root']+witness['G']+[witness['q']])).hexdigest()))
    assert raw['E2'][98]==raw['E2'][106]==54 and (8*34)%83==23
    three=[(84,88),(92,97),(98,106)]
    assert all(raw['E2'][a]==raw['E2'][b] for a,b in three)
    blocks={s:[(a,b) for a,b in three if 27<=((b-a)*s)%83<=56] for s in range(26,42)}
    assert all(blocks.values())
    paths=[src,Path(__file__),HERE/'r3_e2_single_boundary.py',HERE/'r3_e2_repeated_boundary.py',HERE/'r3_e2_next_read.json']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(ordinary_minimum=clock,forced_intervals_by_stride=blocks,plants=plants,coords='raw E2[39,71), header-inclusive; retrospective',
            hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
