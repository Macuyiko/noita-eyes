import json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def check(z,r,x):
    d=r['deck'][:];w=r['word']
    assert len(w)==len(x) and sorted(d)==list(range(83))
    for c,u in zip(x,w):
        h=d.index(c);assert h==2*u+1
        t=h+1;s=z[u];d[h],d[t],d[s]=d[s],d[h],d[t]
    for c,u in zip(reversed(x),reversed(w)):
        t=d.index(c);assert t==2*u+2
        h=t-1;s=z[u];d[h],d[t],d[s]=d[t],d[s],d[h]
    assert d==r['deck']
if __name__=='__main__':
    audit=read(HERE/'audit.json')
    z=read(HERE/'all_panels.json')['recipe']
    x=read(HERE.parents[1]/'data/corpus.json')['full']
    control=read(HERE/'matched.json');ties=read(HERE/'ties.json')
    for key,r in control['examples'].items():check(z,r,control['texts'][key])
    for key,ct in control['texts'].items():
        row=x[key.split('_')[1]]
        assert sorted(row)==sorted(ct)
        for lag in range(1,5):assert sum(row[i]==row[i-lag] for i in range(lag,len(ct)))==sum(ct[i]==ct[i-lag] for i in range(lag,len(ct)))
    for key,r in ties['anchors'].items():check(z,r,x['E4'])
    for key,r in ties['wins'].items():
        seed,p=key.split('_');assert p=='control'
        check(z,r,x['E4']);assert r['word'][59:90]==ties['anchors'][seed]['word'][59:90]
    cnt=[sum(v==0 for key,v in control['scores'].items() if key.startswith(str(j)+'_')) for j in range(5)]
    assert cnt==[7,6,6,7,7] and len(ties['anchors'])==44
    paths=[HERE/n for n in ['audit.json','ties.json','ties.py','pinned.cpp','matched.py','matched.json','validation.py']]
    (HERE/'receipt.json').write_text(json.dumps(dict(cells=audit['cells'],matched=cnt,hypotheses=audit['ties'],reference_attempts=len(ties['anchors']),
          hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}),indent=2))
