import hashlib
import json
from pathlib import Path
import random
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N104|20261103|'+s).encode()).digest()[:8],'big')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def generate(j,lengths):
    s=seed(f'candidate|{j}');rng=random.Random(s);deck=list(range(83));rng.shuffle(deck);k=rng.randrange(20,42);choices=[p for p in range(1,82) if p!=k];S=sorted([0,82]+rng.sample(choices,24));rows=[];words=[]
    for length in lengths:
        d=list(deck);row=[];word=[]
        for _ in range(length):p=rng.choice(S);c=d.pop(p);d.insert(k,c);row.append(c);word.append(p)
        rows.append(row);words.append(word)
    return dict(candidate=j,generation_seed=s,deck=deck,k=k,S=S,H=deck[k],rows=rows,selectors=words,key_sha256=digest(dict(deck=deck,k=k,S=S)))
def main():
    OUT.mkdir();corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';raw=read(corpus)['full'];lengths=[len(raw[n]) for n in NAMES];assert sum(lengths)==1036
    candidates=[generate(i,lengths) for i in range(64)];eligibility=[]
    for s in candidates:
        coverage=len({c for row in s['rows'] for c in row[:-10]});eligibility.append(dict(candidate=s['candidate'],generation_seed=s['generation_seed'],coverage=coverage,eligible=coverage==83,key_sha256=s['key_sha256'],rows_sha256=digest(s['rows'])))
    selected=[s for s,e in zip(candidates,eligibility) if e['eligible']][:4];jobs=[]
    if len(selected)==4:
        for i,s in enumerate(selected):
            mapping=list(range(83));random.Random(seed(f'rename|{i}')).shuffle(mapping)
            for kind in ['original','conjugate']:
                source=dict(s)
                if kind=='conjugate':source.update(deck=[mapping[v] for v in s['deck']],H=mapping[s['H']],rows=[[mapping[v] for v in row] for row in s['rows']]);source['key_sha256']=digest(dict(deck=source['deck'],k=source['k'],S=source['S']))
                source.update(kind=kind,selected_index=i,renaming=mapping if kind=='conjugate' else list(range(83)));order=[v for v in range(83) if v!=s['H']]
                if kind=='conjugate':order=[mapping[v] for v in order]
                name=f'plant{i}_{kind}';folder=OUT/name;folder.mkdir();save(folder/'source.json',source);save(folder/'input.json',dict(n=83,cap=26,H=source['H'],label_order=order,rows=[r[:-10] for r in source['rows']],seed=seed(f'search|{i}')&0x7fffffff,wall=180));jobs.append(name)
    save(OUT/'preparation.json',dict(experiment='N104',corpus_sha256=sha(corpus),lengths=lengths,training_cells=946,suffix_cells=90,eligibility=eligibility,selected=[s['candidate'] for s in selected],jobs=jobs,status='PREPARED' if len(selected)==4 else 'FAILED_ELIGIBILITY',hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','prepare.py','model.py']},tokens_sha256=sha(ROOT/'experiments/bank_tokens/tokens.py')))
    print('N104 selected', [s['candidate'] for s in selected], 'eligible',sum(e['eligible'] for e in eligibility),'of64; no fitting yet.')
if __name__=='__main__':main()
