"""Independent decode and inverse playback for every reported positive fit."""
import hashlib,json,random
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def decode(row,expected):
    chart,deck=row['recipe'],row['deck'].copy()
    assert len(chart)==41 and sorted(deck)==list(range(83))
    reach={0}
    for _ in chart:
        reach.update(slot for u,z in enumerate(chart) if z in reach for slot in (2*u+1,2*u+2))
    assert len(reach)==83
    recovered=[];before106=None
    for i,c in enumerate(expected,row['raw'][0]):
        h=deck.index(c)
        assert h%2==1
        u=(h-1)//2;t=h+1;z=chart[u]
        if i==106:before106=dict(card=c,head=h,input=u)
        recovered.append(u)
        old=deck.copy()
        for src,dst in ((h,t),(t,z),(z,h)):deck[dst]=old[src]
    assert recovered==row['word']
    for c,u in zip(reversed(expected),reversed(recovered),strict=True):
        t=deck.index(c)
        assert t==2*u+2
        h=t-1;z=chart[u]
        deck[h],deck[t],deck[z]=deck[t],deck[z],deck[h]
    assert deck==row['deck']
    start=row['raw'][0]
    assert recovered[41-start:71-start]==recovered[76-start:106-start]
    return dict(raw=row['raw'],distinct=len(set(recovered)),period=len(set(recovered[41-start:76-start])),cell106=before106)
def main():
    corpus=ROOT/'data/corpus.json'
    rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    x=rows['E2']
    cases={}
    rng=random.Random(998);word=[i//2 for i in range(35)];rng.shuffle(word)
    deck=rng.sample(range(83),83)
    trace=[]
    for u in word+word[:30]:
        h,t,z=2*u+1,2*u+2,37+u
        trace.append(deck[h]);deck[h],deck[t],deck[z]=deck[z],deck[h],deck[t]
    for p in HERE.glob('*.json'):
        if p.name in ('audit.json','registration.json'):continue
        r=json.loads(p.read_bytes())
        if 'word' not in r:continue
        a,b=r['raw'];cases[p.stem]=decode(r,trace if p.stem=='plant' else x[a:b])
    assert 'plant' in cases and cases['warm_22']['raw']==[22,118]
    pre=HERE.parent/'three_slot_component_assembly'
    tails={}
    for p in [pre/'eyes.json',*pre.glob('left*.json')]:
        r=json.loads(p.read_bytes())
        if 'word' not in r:continue
        deck=r['deck'].copy()
        for u in r['word']:
            h,t,z=2*u+1,2*u+2,r['recipe'][u]
            deck[h],deck[t],deck[z]=deck[z],deck[h],deck[t]
        s=deck.index(54)
        assert s>0 and s%2==0 and (s-2)//2 in r['word']
        tails[p.stem]=s
    paths=[p for p in HERE.iterdir() if p.suffix in ('.cpp','.py','.json') and p.name not in ('audit.json','registration.json')]+[HERE/'body',HERE/'warm',corpus,pre/'body.py',pre/'local.py']
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    (HERE/'audit.json').write_text(json.dumps(dict(cases=cases,previous_tails=tails,
            hashes={str(p.relative_to(ROOT)):digest(p) for p in paths}),indent=2))
    print({k:v['raw'] for k,v in cases.items()})
if __name__=='__main__':main()
