"""Check all cyclic layouts of 20 read phases separated by 23 reserve phases."""
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path
from head_phase_routes import ROOT,check


def layouts():
    patterns=set()
    for bumps in itertools.combinations_with_replacement(range(20),3):
        g=tuple(bumps.count(i) for i in range(20))
        patterns.add(min(g[i:]+g[:i] for i in range(20)))
    return sorted(patterns)


def make(g):
    rows=[]
    for c in range(3):
        cycle=[]
        extra=80
        for i,b in enumerate(g):
            cycle+=[20*c+i,60+i,*range(extra,extra+b)]
            extra+=b
        row=list(range(83))
        for x,y in zip(cycle,cycle[1:]+cycle[:1]):
            row[x]=y
        rows.append(row)
    return rows


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    src=ROOT/'experiments/hermetic_charts.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    w=json.loads(src.read_text())['plaintext']['E2']
    ct=data['E2'][37:]
    shapes=layouts()
    assert len(shapes)==77
    runs=[]
    for g in shapes:
        rows=make(g)
        r=check(w,ct,rows,7,4,True,False)
        runs.append(dict(gaps=g,key_sha256=hashlib.sha256(json.dumps(rows).encode()).hexdigest(),result=r))
    print(Counter(x['result']['status'] for x in runs),flush=True)
    me=Path(__file__).resolve()
    out=dict(coordinates='E2 raw[37:118); retrospective; exact positive paths through gap 7; all return phase bounds <43',
             runs=runs,hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,src,me,me.with_name('head_phase_routes.py'),me.with_name('head_phase_travel.py')]})
    me.with_suffix('.json').write_text(json.dumps(out))
