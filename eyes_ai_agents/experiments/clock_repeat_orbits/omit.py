from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from lift import HERE, WINDOWS, docker, run


def enumeration(full,name):
    a,i,b,j,length=WINDOWS[name]
    before=[(x,y,j-i) for x,y in zip(full[a][i:i+length],full[b][j:j+length])]
    wanted=defaultdict(list)
    for count in (1,2):
        for omitted in combinations(range(length),count):
            rest=tuple(sorted({edge for k,edge in enumerate(before) if k not in omitted}))
            wanted[rest].append(omitted)
    return list(wanted.items())


def main():
    src=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(src)['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    old=(HERE/'lift.json').read_bytes()
    receipt=json.loads(old)
    assert receipt['corpus_sha256']==sha256(src).hexdigest()
    assert all(r['lower']==65 for r in receipt['trials'])
    assert receipt['control']['recovery']['used']==37
    source=(HERE/'lift.cpp').read_bytes()
    assert receipt['source_sha256']==sha256(source).hexdigest()
    bundles=[]
    for name in ('H2','H3'):
        results=enumeration(full,name)
        for offset in (0,1):
            for part in range(6):
                bundles.append((name,offset,part,results[part::6]))
    answer=[]
    with TemporaryDirectory(prefix='eyes-repeat-omission-') as location:
        root=Path(location)
        (root/'lift.cpp').write_bytes(source)
        docker(root,'g++','-std=c++17','-O3','-Wall','lift.cpp','-o','lift',timeout=50)

        def query(name,offset,part,cases):
            branch=root/f'{name}_{offset}_{part}'
            branch.mkdir()
            shutil.copyfile(root/'lift',branch/'lift')
            rows=[r[offset:] for r in full.values()]
            results,input_hash=run(branch,[(rows,83,e,64) for e,_ in cases])
            return dict(name=name,offset=offset,part=part,input_sha256=input_hash,
                        results=[dict(omitted=o,status=r['status'],nodes=r['nodes'],tests=r['tests'],
                                      fit=r if r['status']=='FIT' else None)
                                 for r,(_,o) in zip(results,cases,strict=True)])

        with ThreadPoolExecutor(max_workers=6) as pool:
            tasks=[pool.submit(query,*v) for v in bundles]
            for ready in as_completed(tasks):
                rec=ready.result()
                answer.append(rec)
                print(rec['name'],rec['offset'],rec['part'],Counter(r['status'] for r in rec['results']),flush=True)
    output=dict(corpus_sha256=sha256(src).hexdigest(),prior_sha256=sha256(old).hexdigest(),
                source_sha256=sha256(source).hexdigest(),
                driver_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                batches=sorted(answer,key=lambda r:(r['name'],r['offset'],r['part'])))
    (HERE/'omit.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
