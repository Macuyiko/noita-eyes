"""Construct physical witnesses for either individual E4 equality at the forced ratio."""
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent


def witness(ct,first,last):
    d,s,n=1,42,83
    target=ct[first]
    count=(1+(last-first)*s)%n
    for hit in itertools.combinations(range(first+1,last),count):
        hit=set(hit)
        def search(t,deck,mapping,word):
            if t==len(ct):return deck,mapping,word
            c=ct[t]
            if c in mapping:heads=[deck.index(mapping[c])]
            elif t==first and t==0:heads=[0]
            elif t in hit:heads=[(deck.index(mapping[target])-d)%n]
            else:heads=range(n)
            for h in heads:
                origin=deck[h]
                if c not in mapping and origin in mapping.values():continue
                if first<t<last and (((h+d)%n==deck.index(mapping[target]))!=(t in hit)):continue
                new=deck.copy()
                j=(h+d)%n
                new[h],new[j]=new[j],new[h]
                ret=search(t+1,new[-s:]+new[:-s],mapping|{c:origin},word+[h])
                if ret:return ret
        result=search(0,list(range(n)),{},[])
        if result:
            _,mapping,word=result
            root=[None]*n
            for c,i in mapping.items():root[i]=c
            unused=iter(sorted(set(range(n))-set(ct)))
            root=[next(unused) if c is None else c for c in root]
            deck=root.copy()
            for h,c in zip(word,ct):
                assert deck[h]==c
                j=(h+d)%n
                deck[h],deck[j]=deck[j],deck[h]
                deck=deck[-s:]+deck[:-s]
            assert word[first]==word[last]
            return dict(word=word,root=root,rootHash=hashlib.sha256(bytes(root)).hexdigest())
    raise ValueError('no witness')

if __name__=='__main__':
    p=HERE.parent/'data/corpus.json'
    ct=json.loads(p.read_bytes())['full']['E4'][51:63]
    # Reverse time for the second probe, so its focus starts near the beginning.
    # First try forward with the first three unconstrained placements fixed by a deterministic construction.
    a=witness(ct,0,10)
    b=witness(ct[::-1],0,8)
    # Right rotation and fixed-offset swap are reversible through spatial reflection.
    # Forward entrance deck is reflection around d+s of the reverse terminal deck.
    deck=b['root'].copy()
    for h in b['word']:
        j=(h+1)%83
        deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-42:]+deck[:-42]
    # read at h'=-h, corresponding to the pre-inverse card at h+1+42.
    forward=[deck[(43-i)%83] for i in range(83)]
    word=[(-h)%83 for h in reversed(b['word'])]
    deck=forward.copy()
    for h,c in zip(word,ct):
        assert deck[h]==c
        j=(h+1)%83
        deck[h],deck[j]=deck[j],deck[h]
        deck=deck[-42:]+deck[:-42]
    assert word[3]==word[11]
    out=dict(d=1,s=42,raw=[51,63],first=a,second=dict(root=forward,word=word,rootHash=hashlib.sha256(bytes(forward)).hexdigest()),corpusHash=hashlib.sha256(p.read_bytes()).hexdigest(),codeHash=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(ct,a['word'],word)
