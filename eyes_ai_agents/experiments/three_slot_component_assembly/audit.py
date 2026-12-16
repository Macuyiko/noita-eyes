from hashlib import sha256
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def audit(record,trace):
    chart,deck,word=record['recipe'],record['deck'][:],record['word']
    assert len(chart)==41 and sorted(deck)==list(range(83))
    reached={0}
    while True:
        more=reached|{s for i,z in enumerate(chart) if z in reached for s in (2*i+1,2*i+2)}
        if reached==more:break
        reached=more
    assert len(reached)==83
    for c,u in zip(trace,word,strict=True):
        pos=deck.index(c)
        assert pos==2*u+1
        head,tail,z=pos,pos+1,chart[u]
        deck[head],deck[tail],deck[z]=deck[z],deck[head],deck[tail]
    for c,u in zip(reversed(trace),reversed(word),strict=True):
        pos=deck.index(c)
        assert pos==2*u+2
        h,t,z=pos-1,pos,chart[u]
        deck[h],deck[t],deck[z]=deck[t],deck[z],deck[h]
    assert deck==record['deck']

def main():
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    x=rows['E2']
    reports={}
    for p in [HERE/'eyes.json',*sorted(HERE.glob('left*.json'))]:
        r=json.loads(p.read_bytes())
        if 'word' not in r:continue
        a,b=r.get('raw',[41,106])
        audit(r,x[a:b])
        w=r['word']
        assert w[41-a:71-a]==w[76-a:106-a]
        reports[p.stem]=[a,b,len(set(w[41-a:76-a])),len(set(w))]
    assert reports['eyes'][2]==20
    rng=random.Random(998)
    word=[i//2 for i in range(35)]
    rng.shuffle(word)
    chart=[0 if i>=18 else 37+i for i in range(41)]
    deck=rng.sample(range(83),83)
    trace=[]
    for u in word+word[:30]:
        h,t,z=2*u+1,2*u+2,chart[u]
        trace.append(deck[h])
        deck[h],deck[t],deck[z]=deck[z],deck[h],deck[t]
    audit(json.loads((HERE/'plant.json').read_bytes()),trace)
    paths=[p for p in HERE.iterdir() if p.suffix in ('.cpp','.py','.json') and p.name not in ('audit.json','registration.json')]+[corpus,HERE/'cluster',HERE/'body']
    audit_record=dict(cases=reports,checks=['forward decode','reverse decode','transitivity','83-card bijection','all 30 ties','planted replay'],
                      hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/'audit.json').write_text(json.dumps(audit_record,indent=2))
    print(reports)
if __name__=='__main__':main()
