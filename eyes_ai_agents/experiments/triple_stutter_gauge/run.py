import hashlib
import itertools
import json
from pathlib import Path
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def conjugate_swap(p,a,b):
    out=list(p); out[a],out[b]=out[b],out[a]
    return tuple(b if x==a else a if x==b else x for x in out)


def main():
    started=time.monotonic(); source=ROOT/'experiments/moving_triple_cycle_types/result.json'
    types=json.loads(source.read_text())['phases'][0]['result']['records'][3]['allowed']
    assert types==[[1,1,1,1,1,1,3],[1,1,1,1,1,4]]
    actions=set()
    for size in (3,4):
        for support in itertools.combinations(range(9),size):
            for tail in itertools.permutations(support[1:]):
                cycle=(support[0],)+tail; p=list(range(9))
                for a,b in zip(cycle,cycle[1:]+cycle[:1]): p[a]=b
                actions.add(tuple(p))
    assert len(actions)==924
    generators=[(0,1),(1,2),(3,4),(4,5),(5,6),(6,7),(7,8)]
    remaining=set(actions); orbits=[]
    while remaining:
        representative=min(remaining); seen={representative}; queue=[representative]
        for p in queue:
            for a,b in generators:
                q=conjugate_swap(p,a,b)
                if q not in seen: assert q in actions; seen.add(q); queue.append(q)
        remaining-=seen
        orbits.append({'representative':representative,'size':len(seen),'stabilizer_size':4320//len(seen),'members':sorted(seen)})
    assert len(orbits)==9
    paths=[source,HERE/'PLAN.md',Path(__file__)]
    result={'status':'COMPLETE','initial_blank':[0,1,2],'group_order':4320,'actions':len(actions),'orbits':orbits,
            'seconds':time.monotonic()-started,'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('orbits',[(o['size'],o['stabilizer_size']) for o in orbits],'seconds',result['seconds'])


if __name__=='__main__': main()
