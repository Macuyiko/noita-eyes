from four_binary_q import *
from pathlib import Path
import random
P=Path(__file__)
def replay(v):
    assert v['roots']['E2']==v['roots']['W1']
    p=v['perm'];root=v['roots']['W1']
    assert all(sorted(q)==list(range(83)) for q in (p,root))
    used=set(v['used'])
    for h in used:
        assert (p.index(0) if h==0 else h-1) not in used
    heads={}
    start=v.get('start',25)
    for k,end in [('E2',106),('W1',96)]:
        pos=[root.index(i) for i in range(83)]
        for t in range(start,end):
            h=pos[data[k][t]]
            heads[k,t]=h
            assert h in used
            pos=[p.index(c) for c in pos] if h==0 else [(c-1)%83 for c in pos]
        if k=='W1':
            assert pos[data[k][96]]==heads['E2',43]-1
    assert {q for q,h in heads.items() if not h}==set(map(tuple,v['events']))
    for t in range(-18,16):
        if t not in v['edits']:assert len({heads[k,a+t] for k,a in anchors})==1
    assert sum(heads[a]==heads[b] for a,b in setup(data)[0].values() if a in heads and b in heads)==47
    return dict(first=start,n=len(heads),heads=len(set(heads.values())),events=v['events'],forbidden=pos[data['W1'][96]],key_hash=sha256(json.dumps(v,sort_keys=True).encode()).hexdigest())
def main():
    files=[P,src]+[P.with_name('four_binary_'+s+'.py') for s in ('q','fork','join','tape','earlier','clock','closure','edits')]
    docs=[]
    for s in ('fork','join','tape','earlier'):
        path=P.with_name('four_binary_'+s+'.json');files.append(path)
        keys=json.loads(path.read_bytes())
        if s=='fork':
            assert min(z['min_disagreements'] for z in keys['docs'])==21
        else:docs.extend(replay(v) for v in keys if 'perm' in v)
    assert len(docs)==2
    checks=[]
    for e,b,j in cases():
        f,ids=expand(e,b,j)
        no=bool(closure(f,ids))
        ids['W1',96]=2000
        left=any(not closure(f|z,ids) for z in [set(),{('W1',96)}])
        ids['E2',106]=2001
        right=[i for i in range(4) if not closure(f|{x for r,x in enumerate([('W1',96),('E2',106)]) if i&(1<<r)},ids)]
        checks.append((e,j,no,left,right))
    assert checks[-2][2:]==(False,False,[]) and checks[-1][-1]==[2]
    assert data['E2'][35]==data['E2'][43]==40 and data['W1'][87]==data['W1'][96]==10
    assert data['E2'][98]==data['E2'][106]==54
    rng=random.Random(2112)
    for q in range(1,83):
        p=rng.sample(range(83),83)
        u=p.index(0);p[u],p[q]=p[q],p[u]
        z=p[:]
        for t in range(1,20):
            h=z.index(0)
            assert h==(q+1-t)%83
            z=z[1:]+z[:1]
            assert z.index(0)==(h-1)%83
    print(docs,checks)
    P.with_suffix('.json').write_text(json.dumps(dict(docs=docs,checks=checks,seed=2112,axis_checks=82*19,coordinates='raw zero-based header-inclusive. checks = edits,j,core rejected,W1 96 passes relaxation,both end masks surviving (1 W1 trigger,2 E2 trigger)',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
