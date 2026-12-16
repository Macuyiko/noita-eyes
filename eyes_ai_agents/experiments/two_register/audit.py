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

def violations(rows):
    coordinates=[(p,t) for p,row in rows.items() for t in range(2,2*len(row)//3)]
    current=[rows[p][t] for p,t in coordinates]
    previous=[rows[p][t-1] for p,t in coordinates]
    older=[rows[p][t-2] for p,t in coordinates]
    output=[]
    for r in range(1,83):
        for a in range(83):
            residual=[(c-r*x-a*y*y)%83 for c,y,x in zip(current,previous,older,strict=True)]
            for b in range(83):
                seen=0
                first=-1
                for t,(base,y) in enumerate(zip(residual,previous,strict=True)):
                    seen|=1<<((base-b*y)%83)
                    if seen.bit_count()==42:
                        first=t
                        break
                output.append(first)
    return coordinates,output

def main():
    source=ROOT/'data/corpus.json'
    record=HERE/'result.json'
    result=json.loads(record.read_bytes())
    assert all(digest(ROOT/path)==h for path,h in result['hashes'].items())
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036 and result['gate']
    keys=[(r,a,b) for r in range(1,83) for a in range(83) for b in range(83)]
    plant_audits=[]
    for p in result['plants']:
        rng=random.Random(p['seed'])
        key=rng.choice(keys);active=rng.sample(range(83),37)
        assert list(key)==p['key'] and active==p['active']
        r,a,b=key
        for panel,shape in rows.items():
            generated=[rng.randrange(83),rng.randrange(83)];plain=[]
            for _ in range(len(shape)-2):
                code=rng.choice(active);plain.append(code)
                generated.append((r*generated[-2]+a*generated[-1]**2+b*generated[-1]+code)%83)
            assert generated==p['rows'][panel] and plain==p['plain'][panel]
            for t,code in enumerate(plain,2):
                assert (generated[t]-a*generated[t-1]**2-b*generated[t-1]-code)*pow(r,-1,83)%83==generated[t-2]
            assert p['fit']['decoded'][panel]==plain
        assert p['fit']['survivors']==[p['key']] and p['fit']['selected']==p['key']
        assert p['fit']['suffix_correct']==p['fit']['suffix_size']==348
        plant_audits.append(p['seed'])
    perm=list(range(83));random.Random(616555).shuffle(perm)
    assert perm==result['control_permutation'] and len(set(perm))==83
    control={p:[perm[x] for x in row] for p,row in rows.items()}
    certificates=[]
    for name,data in [('actual',rows),('control',control)]:
        coordinates,found=violations(data)
        expected=result['results'][name]
        assert list(map(list,coordinates))==expected['coordinates']
        assert len(found)==564898 and all(t>=0 for t in found)
        assert sorted(Counter(found).items())==list(map(tuple,expected['violation_histogram']))
        h=sha256(b''.join(struct.pack('<h',t) for t in found)).hexdigest()
        assert h==expected['violations_sha256'] and not expected['survivors']
        latest=max(found)
        certificates.append(dict(dataset=name,keys=len(found),latest_violation_index=latest,
                                 latest_raw_coordinate=coordinates[latest],hash=h))
        print(name,'all564898 keys independently rejected','latest',latest,coordinates[latest],flush=True)
    # Check affine chart absorption without fitting any new parameters.
    rng=random.Random(616777)
    for _ in range(4096):
        r=rng.randrange(1,83);a=rng.randrange(83);b=rng.randrange(83)
        u=rng.randrange(1,83);v=rng.randrange(83)
        x,y,c=[rng.randrange(83) for _ in range(3)]
        transformed=((u*c+v)-r*(u*x+v)-a*(u*y+v)**2-b*(u*y+v))%83
        effective=(u*(c-r*x-(a*u)*y*y-(2*a*v+b)*y)+(1-r-b)*v-a*v*v)%83
        assert transformed==effective
    paths=[source,record,HERE/'PLAN.md',HERE/'run.py',Path(__file__)]
    output=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
                plants=plant_audits,affine_chart_checks=4096,certificates=certificates)
    (HERE/'audit.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
