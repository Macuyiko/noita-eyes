import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/naugam_irregular_bdd'))
from model import masks
from random import Random
D=json.loads((ROOT/'data/corpus.json').read_text());actual=[D['full'][k] for k in D['names']]
rng=Random(102100)
# A size-37 universally no-double chart whose largest legal extension also has size 37.
odd=set(rng.sample(range(37),9));p=0;H=[]
for i in range(37):
    H.append(p);p=(p+41*(2+(i in odd)))%83
q=H[8];root=(q-8)%83
first=rng.sample([h for h in H if root not in (h,(h+33)%83)],9)
key=rng.sample(range(83),83);j=key.index(66);key[root],key[j]=key[j],key[root]
rows=[];words=[]
for r,h in zip(actual,first):
    w=[h,q]+rng.choices(H,k=len(r)-2);deck=key.copy();page=[]
    for a in w:
        page.append(deck[a]);j=(a+33)%83;deck[a],deck[j]=deck[j],deck[a];deck=deck[-8:]+deck[:-8]
    rows.append(page);words.append(w)
for name,pages in [('actual',actual),('plant',rows)]:
    assert len({r[0] for r in pages})==9 and all(r[1]==66 for r in pages)
    with (HERE/(name+'.hits')).open('w') as f:
        for row in pages:
            times=[t for t,c in enumerate(row) if c==66]
            print(len(times),*times,file=f)
(HERE/'plant.json').write_text(json.dumps(dict(mask=sorted(H),q=q,key=key,words=words,rows=rows),separators=(',',':')))
