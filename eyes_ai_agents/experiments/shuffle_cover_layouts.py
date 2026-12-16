"""Audit the free-layout witnesses and enumerate evenly spaced 60-slot read sets."""
import hashlib
import itertools
import json
import math
from pathlib import Path
from shuffle_cover import table


if __name__=='__main__':
    source=Path(__file__).with_name('shuffle_cover.json')
    reports={}
    for seed,result in json.loads(source.read_text())['results'].items():
        if result['status']!='yes':
            continue
        rows=table(int(seed),83,3)
        assert hashlib.sha256(bytes(itertools.chain.from_iterable(rows))).hexdigest()==result['key_sha256']
        reserve=set(result['reserve'])
        safe=[sum(p[h] in reserve for p in rows) for h in range(83) if h not in reserve]
        distances=[]
        for a,b in itertools.combinations(rows,2):
            inv_a={x:i for i,x in enumerate(a)}
            inv_b={x:i for i,x in enumerate(b)}
            distances.append([sum(x!=y for x,y in zip(a,b)),
                              sum(inv_a[h]!=inv_b[h] for h in range(83) if h not in reserve)])
        assert min(a for a,b in distances)>=28 and max(a for a,b in distances)>=38
        assert min(b for a,b in distances)>=14 and max(b for a,b in distances)>=19
        count=0
        for s in range(1,42):
            for o in range(83):
                h={(o+i*s)%83 for i in range(60)}
                count+=all(any(p[x] not in h for p in rows) for x in h)
        reports[seed]=dict(safe_class_assignments=math.prod(safe),pair_distances=distances,strided=count)
    print('safe assignments',sorted(r['safe_class_assignments'] for r in reports.values()))
    print('strided',sum(r['strided'] for r in reports.values()))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=reports,
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                (source,source.with_suffix('.py'),Path(__file__))})))
