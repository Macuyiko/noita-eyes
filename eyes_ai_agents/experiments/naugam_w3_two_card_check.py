import json
from hashlib import sha256
from pathlib import Path
here=Path('experiments')
f=here/'naugam_w3_nine.json'
e=json.loads(f.read_bytes())
w=e['word']
for k in (31,32):
    pairs={(a,b) for a in range(k) for b in range(83) if a!=b}
    counts=[]
    for v in w:
        nxt=set()
        for h in range(k):
            j=(h+30)%83
            move=[((j if x==h else h if x==j else x)+11)%83 for x in range(83)]
            nxt.update((move[a],move[b]) for a,b in pairs if ((a==h)==(v==11)) and ((b==h)==(v==64)))
        pairs=nxt
        counts.append(len(pairs))
    print(k,counts)
heads,origins=e['results']['32']['witness']
rename=dict(zip(origins,w))
assert len(rename)==len(set(w))
deck=list(range(83))
for h,v in zip(heads,w,strict=True):
    assert rename[deck[h]]==v
    j=(h+30)%83
    deck[h],deck[j]=deck[j],deck[h]
    deck=deck[-11:]+deck[:-11]
