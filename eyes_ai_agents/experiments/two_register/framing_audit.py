import itertools
import json
import random
import struct
from collections import Counter
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def main():
    source=ROOT/'data/corpus.json';record=HERE/'framing.json'
    result=json.loads(record.read_bytes());rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036 and result['gate']
    assert all(digest(ROOT/path)==h for path,h in result['hashes'].items())
    keys=list(itertools.product(range(1,83),range(83),range(83)))
    for p in result['plants']:
        rng=random.Random(p['seed']);key=rng.choice(keys);active=rng.sample(range(83),37)
        assert list(key)==p['key'] and active==p['active']
        r,a,b=key
        for panel,shape in rows.items():
            generated=[rng.randrange(83) for _ in range(3)];plain=[]
            for _ in range(len(shape)-3):
                code=rng.choice(active);plain.append(code)
                generated.append((r*generated[-2]+a*generated[-1]**2+b*generated[-1]+code)%83)
            assert generated==p['rows'][panel] and plain==p['plain'][panel]==p['fit']['decoded'][panel]
            for t,code in enumerate(plain,3):
                assert pow(r,-1,83)*(generated[t]-a*generated[t-1]**2-b*generated[t-1]-code)%83==generated[t-2]
        assert p['fit']['survivors']==[p['key']] and p['fit']['selected']==p['key']
        assert p['fit']['suffix_correct']==p['fit']['suffix_size']==348
    permutation=list(range(83));random.Random(616555).shuffle(permutation)
    assert permutation==result['control_permutation']
    control={p:[permutation[x] for x in row] for p,row in rows.items()}
    certificates=[]
    for name,data in [('actual',rows),('control',control)]:
        coordinates=[(p,t) for p,row in data.items() for t in range(3,2*len(row)//3)]
        triples=[(data[p][t-2],data[p][t-1],data[p][t]) for p,t in coordinates]
        output=[]
        for r in range(1,83):
            for a in range(83):
                residual=[((c-r*x-a*y*y)%83,y) for x,y,c in triples]
                for b in range(83):
                    mask=0;first=-1
                    for t,(base,y) in enumerate(residual):
                        mask|=1<<((base-b*y)%83)
                        if mask.bit_count()==42:
                            first=t;break
                    output.append(first)
        fit=result['results'][name]
        assert all(t>=0 for t in output) and len(output)==564898 and not fit['survivors']
        assert list(map(list,coordinates))==fit['coordinates']
        assert sorted(Counter(output).items())==list(map(tuple,fit['violation_histogram']))
        h=sha256(b''.join(struct.pack('<h',t) for t in output)).hexdigest()
        assert h==fit['violations_sha256']
        latest=max(output)
        certificates.append(dict(dataset=name,keys=len(output),latest_violation_index=latest,
                                 latest_raw_coordinate=coordinates[latest],hash=h))
        print(name,'external all keys rejected','latest',coordinates[latest],flush=True)
    paths=[source,record,HERE/'run.py',HERE/'framing.py',HERE/'FRAMING_PLAN.md',Path(__file__)]
    out=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
             plants=[p['seed'] for p in result['plants']],certificates=certificates)
    (HERE/'framing_audit.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
