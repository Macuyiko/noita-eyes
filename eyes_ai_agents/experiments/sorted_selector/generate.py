"""Declared64candidate coverage conditioning before any fitting."""
import hashlib
import json
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(kind,i,short=False):return int.from_bytes(hashlib.sha256(f'N95|20261103|{kind}|{i}'.encode()).digest()[:4 if short else 8],'big') & (0x7fffffff if short else (1<<64)-1)
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def candidate(j,lengths):
    rng=random.Random(seed('candidate',j));deck=list(range(83));rng.shuffle(deck);k=rng.randrange(83);forced={0,82}-{k}
    S=sorted(forced|set(rng.sample(sorted(set(range(83))-{k}-forced),26-len(forced))));rows=[];slots=[]
    for length in lengths:
        d=list(deck);row=[];q=[]
        for _ in range(length):p=rng.choice(S);c=d.pop(p);d.insert(k,c);row.append(c);q.append(p)
        rows.append(row);slots.append(q)
    return dict(key=dict(deck=deck,depth=k,active=S),rows=rows,slots=slots)
def create():
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=json.loads(corpus.read_text())['full'];lengths=[len(full[n]) for n in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']];assert sum(lengths)==1036
    OUT.mkdir();summary=[];selected=[];sources={}
    for j in range(64):
        source=candidate(j,lengths);coverage=len({b for row in source['rows'] for b in row[:-10]})
        summary.append(dict(candidate=j,seed=seed('candidate',j),coverage=coverage,key_sha256=digest(source['key']),rows_sha256=digest(source['rows']),slots_sha256=digest(source['slots'])))
        if coverage==83 and len(selected)<4:selected.append(j);sources[j]=source
    save(OUT/'eligibility.json',dict(candidates=summary,selected=selected,rule='first4trainingcoverage83/all64generatedbeforefits',corpus_sha256=sha(corpus),lengths=lengths))
    assert len(selected)==4,'Fewer4eligible;no replacement/fit'
    for i,j in enumerate(selected):
        s=sources[j];perm=list(range(83));random.Random(seed('rename',i)).shuffle(perm)
        for renamed in [False,True]:
            transform=perm if renamed else list(range(83));name=f'plant{i}_'+('renamed' if renamed else 'original');folder=OUT/name;folder.mkdir();key=dict(deck=[transform[b] for b in s['key']['deck']],depth=s['key']['depth'],active=s['key']['active'])
            source=dict(rows=[[transform[b] for b in row] for row in s['rows']],slots=s['slots'],key=key,key_sha256=digest(key),candidate_index=j,candidate_seed=seed('candidate',j),selection_index=i,renaming=transform)
            save(folder/'source.json',source);save(folder/'input.json',dict(rows=[row[:-10] for row in source['rows']],n=83,cap=26,H=key['deck'][key['depth']],label_order=transform,seed=seed('search',i,True),wall=180))
    print('64candidates saved;selectedFIRSTeligible',selected,'no fit yet',flush=True)
