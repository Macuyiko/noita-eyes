from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from run import HERE, check, docker, literal_times

NODES,SECONDS=5_000_000,60


def bytes_for(types,occ):
    data=['1',str(len(types))]
    data.extend(' '.join(map(str,q)) for q in types)
    data.extend(' '.join(map(str,(len(times),*sorted(times)))) for times in occ)
    return ('\n'.join(data)+'\n').encode()


def query(place,rows,types):
    observed=literal_times(rows,83)
    payload=bytes_for(types,observed)
    (place/'jobs').write_bytes(payload)
    docker(place,'/w/join','jobs','out',NODES,SECONDS,timeout=80+35*len(types))
    body=iter((place/'out').read_text().splitlines())
    status,nodes,complete,types_count=map(int,next(body).split())
    found=[]
    for _ in range(types_count):
        length,cap,copies,layouts,*patterns=map(int,next(body).split())
        info=dict(length=length,cap=cap,copies=copies,layouts=layouts,patterns=patterns)
        assert len(patterns)==(copies if status==1 else 0)
        found.append(info)
    assert sorted((r['length'],r['cap'],r['copies']) for r in found)==sorted(types)
    witness=[]
    if status==1:
        ranks=list(map(int,next(body).split()))
        assert sorted(ranks)==list(range(83))
        start=0
        for r in found:
            length=r['length']
            for mask in r['patterns']:
                deck=[ranks.index(x) for x in range(start,start+length)]
                heads=[h for h in range(length) if mask&(1<<h)]
                assert len(heads)==r['cap'] and check(observed,deck,heads)
                witness.append(dict(deck=deck,heads=heads))
                start+=length
        assert start==83
        lookup={label:(i,rank) for i,pile in enumerate(witness) for rank,label in enumerate(pile['deck'])}
        for trace in rows:
            piles=[entry['deck'].copy() for entry in witness]
            desired=[]
            for t,c in enumerate(trace):
                i,pos=lookup[c]
                h=(pos-t)%len(piles[i])
                assert h in witness[i]['heads']
                desired.append(piles[i][h])
                piles=[pool[1:]+pool[:1] for pool in piles]
            assert desired==trace
    assert next(body,None) is None
    return dict(status=('NO','FIT','CAP')[status],nodes=nodes,catalogue_complete=bool(complete),
                input_sha256=sha256(payload).hexdigest(),types=found,witness=witness,
                witness_sha256=sha256(json.dumps(witness).encode()).hexdigest() if witness else None)


def main():
    corpus=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(corpus)['full']
    assert sum(map(len,full.values()))==1036
    base=(HERE/'result.json').read_bytes()
    bins=(HERE/'disjoint.json').read_bytes()
    initial,joined=json.loads(base),json.loads(bins)
    assert joined['prior_sha256']==sha256(base).hexdigest()
    assert sha256(corpus).hexdigest()==joined['corpus_sha256']
    codes={n:(HERE/n).read_bytes() for n in ('join.cpp','orbit.cpp')}
    assert sha256(codes['orbit.cpp']).hexdigest()==initial['source_sha256']
    cases=[]
    control=initial['controls'][0]
    template=Counter((len(p['deck']),len(p['heads'])) for p in control['pools'])
    cases.append(('plant',control['rows'],[(l,k,n) for (l,k),n in template.items()]))
    for r in joined['outcomes']:
        if r['max_length']!=22:
            continue
        assert r['status']=='OPTIMAL'
        shift=r['offset']
        types=[tuple(row[:3]) for row in r['types_used']]
        cases.append((f'raw{shift}',[p[shift:] for p in full.values()],types))
    assert len(cases)==3
    result=[]
    with TemporaryDirectory(prefix='eyes-orbit-join-') as tmp:
        home=Path(tmp)
        for n,blob in codes.items():
            (home/n).write_bytes(blob)
        docker(home,'g++','-std=c++17','-O3','-Wall','join.cpp','-o','join',timeout=45)

        def task(name,rows,types):
            place=home/name
            place.mkdir()
            shutil.copyfile(home/'join',place/'join')
            return dict(label=name,**query(place,rows,types))

        positive=task(*cases[0])
        assert positive['status']=='FIT'
        print('physical control',positive['nodes'],flush=True)
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs=[pool.submit(task,*case) for case in cases[1:]]
            for pending in as_completed(jobs):
                entry=pending.result()
                result.append(entry)
                print(entry['label'],entry['status'],entry['nodes'],
                      [r['layouts'] for r in entry['types']],flush=True)
    out=dict(corpus_sha256=sha256(corpus).hexdigest(),prior_sha256=sha256(bins).hexdigest(),
             driver_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
             source_sha256={n:sha256(blob).hexdigest() for n,blob in codes.items()},
             control=positive,trials=sorted(result,key=lambda r:r['label']),
             config=dict(nodes=NODES,seconds=SECONDS,workers=2))
    (HERE/'join.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
