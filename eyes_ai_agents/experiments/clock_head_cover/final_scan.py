from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from run_cover import HERE, STATUSES, bytes_for, cover, docker, replay, run, sets_for, tiny_fixtures

MAX_NODES, INDEP_SECONDS = 3_000_000,65
MAX_TESTS, RANK_SECONDS = 20_000_000_000,110


def head_run(where,instances):
    inputs = bytes_for(instances)
    (where/'jobs').write_bytes(inputs)
    docker(where,'/w/headsets','jobs','out',MAX_NODES,INDEP_SECONDS,
           timeout=30+INDEP_SECONDS*len(instances))
    out = []
    for line,(shapes,cap) in zip((where/'out').read_text().splitlines(),instances,strict=True):
        width,status,nodes,closed,*ranks = map(int,line.split())
        assert width==cap
        rec = dict(cap=cap,status=STATUSES[status],nodes=nodes,closed=closed)
        if status==1:
            used = cover(shapes,ranks,len(shapes))
            assert len(used)<=cap and sorted(ranks)==list(range(len(shapes)))
            rec.update(ranks=ranks,heads=used)
        else:
            assert not ranks
        out.append(rec)
    return out,sha256(inputs).hexdigest()


def main():
    blob = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus = json.loads(blob)
    rows = [corpus['full'][n] for n in corpus['names']]
    assert len(rows)==9 and sum(map(len,rows))==1036
    plain = (HERE/'result.json').read_bytes()
    seed = json.loads(plain)
    previous = (HERE/'stretch.json').read_bytes()
    narrow = json.loads(previous)
    assert [r['status'] for r in narrow['trials']]==['NO']*8
    source = {p:(HERE/p).read_bytes() for p in ('cover.cpp','headsets.cpp')}
    assert seed['source_sha256']==sha256(source['cover.cpp']).hexdigest()
    audited = tiny_fixtures()
    candidates = []
    with TemporaryDirectory(prefix='eyes-head-set-check-') as temp:
        directory = Path(temp)
        for name,body in source.items():
            (directory/name).write_bytes(body)
        docker(directory,'g++','-std=c++17','-O3','-Wall','headsets.cpp','-o','headsets')
        docker(directory,'g++','-std=c++17','-O3','-Wall','cover.cpp','-o','cover')
        oracle,test_hash = head_run(directory,[(p['shapes'],p['cap']) for p in audited])
        assert all(test['status']==('FIT' if r['fit'] else 'NO') for test,r in zip(oracle,audited,strict=True))
        control = seed['calibration'][0]
        positive,control_hash = head_run(directory,[(sets_for(control['rows'],83),control['width'])])
        assert positive[0]['status']=='FIT'
        positive[0]['key_sha256']=replay(control['rows'],positive[0])
        print('independent head-set search passed',len(oracle),'tiny cases and full shuffled control',flush=True)

        def query(kind,offset,width):
            place = directory/f'{kind}{offset}_{width}'
            place.mkdir()
            shutil.copyfile(directory/kind,place/kind)
            actual = [r[offset:] for r in rows]
            q = [(sets_for(actual,83),width)]
            if kind=='headsets':
                rec,source_hash = head_run(place,q)
            else:
                rec,source_hash = run(place,q,mode=1,seconds=RANK_SECONDS,max_tests=MAX_TESTS)
            ret = rec[0]
            if ret['status']=='FIT':
                ret['key_sha256']=replay(actual,ret)
            return dict(kind=kind,offset=offset,input_sha256=source_hash,**ret)

        with ThreadPoolExecutor(max_workers=6) as pool:
            jobs = [pool.submit(query,'headsets',s,50) for s in (0,1)]
            jobs.extend(pool.submit(query,'cover',s,w) for w in range(51,55) for s in (0,1))
            for complete in as_completed(jobs):
                out = complete.result()
                candidates.append(out)
                print({k:v for k,v in out.items() if k not in ('ranks','heads')},flush=True)
    record = dict(corpus_sha256=sha256(blob).hexdigest(),prior_sha256=sha256(previous).hexdigest(),
                  code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  cpp_sha256={p:sha256(b).hexdigest() for p,b in source.items()},
                  tiny=len(oracle),tiny_input_sha256=test_hash,
                  control=positive[0],control_input_sha256=control_hash,
                  trials=sorted(candidates,key=lambda r:(r['kind'],r['offset'],r['cap'])),
                  config=dict(MAX_NODES=MAX_NODES,INDEP_SECONDS=INDEP_SECONDS,MAX_TESTS=MAX_TESTS,
                              RANK_SECONDS=RANK_SECONDS,workers=6))
    (HERE/'final.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
