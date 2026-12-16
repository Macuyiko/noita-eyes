"""Fresh full-span calibration source; never imported by worker."""
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(kind,i,short=False):return int.from_bytes(hashlib.sha256(f'N93|20261103|{kind}|{i}'.encode()).digest()[:4 if short else 8],'big') & (0x7fffffff if short else ((1<<64)-1))
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def create():
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(corpus.read_text())['full'];lengths=[len(full[n]) for n in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']];assert sum(lengths)==1036
    out=HERE/'results';out.mkdir();names=[]
    for i in range(4):
        rng=random.Random(seed('plant',i));d=list(range(83));rng.shuffle(d);k=rng.randrange(83)
        forced={0,82}-{k};available=sorted(set(range(83))-{k}-forced);S=sorted(forced|set(rng.sample(available,26-len(forced))));rows=[];slots=[]
        for length in lengths:
            deck=list(d);row=[];q=[]
            for _ in range(length):p=rng.choice(S);c=deck.pop(p);deck.insert(k,c);row.append(c);q.append(p)
            rows.append(row);slots.append(q)
        perm=list(range(83));random.Random(seed('rename',i)).shuffle(perm)
        for renamed in [False,True]:
            name=f'plant{i}_'+('renamed' if renamed else 'original');folder=out/name;folder.mkdir();names.append(name)
            trans=perm if renamed else list(range(83));key=dict(deck=[trans[c] for c in d],depth=k,active=S)
            source=dict(rows=[[trans[c] for c in row] for row in rows],slots=slots,key=key,renaming=trans,plant_seed=seed('plant',i),rename_seed=seed('rename',i),
                key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True,separators=(',',':')).encode()).hexdigest())
            save(folder/'source.json',source)
            save(folder/'input.json',dict(rows=[row[:-10] for row in source['rows']],n=83,cap=26,H=trans[d[k]],label_order=trans,seed=seed('search',i,True),wall=180))
    return names
if __name__=='__main__':print(create())
