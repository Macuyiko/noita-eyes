from concurrent.futures import ThreadPoolExecutor,as_completed
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from run import FROZEN, HERE, docker, physical, rank_search, shapes

TESTS,SECONDS=20_000_000_000,100


def main():
    blob=(HERE.parent.parent/'data'/'corpus.json').read_bytes()
    full=json.loads(blob)['full']
    assert len(full)==9 and sum(map(len,full.values()))==1036
    previous=(HERE/'result.json').read_bytes()
    receipt=json.loads(previous)
    assert receipt['corpus_sha256']==sha256(blob).hexdigest()
    assert receipt['code_sha256']==sha256((HERE/'run.py').read_bytes()).hexdigest()
    assert all(q['trials'][-1]['status']=='NO' for q in receipt['trials'])
    code=(FROZEN/'cover.cpp').read_bytes()
    assert sha256(code).hexdigest()==receipt['cover_sha256']
    results=[]
    with TemporaryDirectory(prefix='eyes-marker-52-') as tmp:
        home=Path(tmp)
        (home/'cover.cpp').write_bytes(code)
        docker(home,'g++','-std=c++17','-O3','-Wall','cover.cpp','-o','cover',timeout=50)

        def task(r):
            offset,markers=r['offset'],r['markers']
            rows=[q[offset:] for q in full.values()]
            _,times,_=shapes(rows,markers)
            local=home/(str(offset)+'_'+'_'.join(map(str,markers)))
            local.mkdir()
            shutil.copyfile(home/'cover',local/'cover')
            response,source=rank_search(local,[(times,52-len(markers))],mode=1,seconds=SECONDS,max_tests=TESTS)
            fit=response[0]
            if fit['status']=='FIT':
                fit['key_sha256']=physical(rows,markers,fit['ranks'],fit['heads'])
            return dict(offset=offset,markers=markers,total_cap=52,input_sha256=source,**fit)

        with ThreadPoolExecutor(max_workers=6) as pool:
            jobs=[pool.submit(task,r) for r in receipt['trials']]
            for ready in as_completed(jobs):
                r=ready.result()
                results.append(r)
                print(r['offset'],r['markers'],r['status'],r['tests'],flush=True)
    output=dict(corpus_sha256=sha256(blob).hexdigest(),prior_sha256=sha256(previous).hexdigest(),
                driver_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                config=dict(tests=TESTS,seconds=SECONDS,workers=6),
                trials=sorted(results,key=lambda r:(r['offset'],r['markers'])))
    (HERE/'compare.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
