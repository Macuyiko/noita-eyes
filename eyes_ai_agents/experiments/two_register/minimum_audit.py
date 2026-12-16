import json
import struct
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def main():
    source=ROOT/'data/corpus.json';record=HERE/'minimum.json'
    result=json.loads(record.read_bytes());rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    assert all(digest(ROOT/path)==h for path,h in result['hashes'].items())
    framing=json.loads((HERE/'framing.json').read_bytes())
    permutation=framing['control_permutation']
    control={p:[permutation[x] for x in row] for p,row in rows.items()}
    # Attaining upper bounds for every framed model, independently decoded.
    for item in result['results']:
        data=rows if item['dataset']=='actual' else control
        r,a,b=item['fit']['key'];start=item['start']
        support={(row[t]-r*row[t-2]-a*row[t-1]**2-b*row[t-1])%83
                 for row in data.values() for t in range(start,2*len(row)//3)}
        assert sorted(support)==item['fit']['support'] and len(support)==item['fit']['minimum']
    certificates=[]
    # The raw3 prefix set is a subset of the raw2 set for every key.
    # A raw3 lower bound therefore certifies both framing lower bounds.
    for name,data in [('actual',rows),('control',control)]:
        target=next(x['fit']['minimum'] for x in result['results'] if x['start']==3 and x['dataset']==name)
        coordinates=[(p,t) for p,row in data.items() for t in range(3,2*len(row)//3)]
        triples=[(data[p][t-2],data[p][t-1],data[p][t]) for p,t in coordinates]
        indices=[]
        for r in range(1,83):
            for a in range(83):
                residual=[((c-r*x-a*y*y)%83,y) for x,y,c in triples]
                for b in range(83):
                    mask=0;found=-1
                    for t,(base,y) in enumerate(residual):
                        mask|=1<<((base-b*y)%83)
                        if mask.bit_count()==target:
                            found=t;break
                    assert found>=0
                    indices.append(found)
        assert len(indices)==564898
        h=sha256(b''.join(struct.pack('<h',i) for i in indices)).hexdigest()
        latest=max(indices)
        certificates.append(dict(dataset=name,lower_bound=target,keys=len(indices),
                                 indices_sha256=h,latest_index=latest,latest_coordinate=coordinates[latest]))
        print(name,'exact minimum',target,'all keys checked; latest',coordinates[latest],flush=True)
    paths=[source,record,HERE/'minimum.py',HERE/'MINIMUM_PLAN.md',Path(__file__),HERE/'framing.json']
    out=dict(hashes={str(p.relative_to(ROOT)):digest(p) for p in paths},
             raw3_subset_implies_raw2_lower_bound=True,upper_bounds_checked=4,certificates=certificates)
    (HERE/'minimum_audit.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
