from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from run_cover import HERE, TESTS, SECONDS, docker, replay, run, sets_for


def main():
    corpus = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    raw = json.loads(corpus)
    rows = [raw['full'][n] for n in raw['names']]
    assert sum(map(len,rows))==1036 and len(rows)==9
    previous = (HERE/'result.json').read_bytes()
    receipt = json.loads(previous)
    assert receipt['corpus_sha256']==sha256(corpus).hexdigest()
    assert receipt['runner_sha256']==sha256((HERE/'run_cover.py').read_bytes()).hexdigest()
    assert all(c['result']['status']=='FIT' for c in receipt['calibration'])
    assert max(r['cap'] for r in receipt['trials'])==42
    assert all(r['status']=='NO' for r in receipt['trials'])
    source = (HERE/'cover.cpp').read_bytes()
    assert receipt['source_sha256']==sha256(source).hexdigest()
    result = []
    with TemporaryDirectory(prefix='eyes-head-wider-') as temp:
        home=Path(temp)
        (home/'cover.cpp').write_bytes(source)
        docker(home,'g++','-std=c++17','-O3','-Wall','cover.cpp','-o','cover')

        def request(offset,width):
            where = home/f's{offset}_{width}'
            where.mkdir()
            shutil.copyfile(home/'cover',where/'cover')
            shape = [r[offset:] for r in rows]
            output,request_hash = run(where,[(sets_for(shape,83),width)],mode=1)
            r = output[0]
            if r['status']=='FIT':
                r['key_sha256'] = replay(shape,r)
            return dict(offset=offset,input_sha256=request_hash,**r)

        with ThreadPoolExecutor(max_workers=6) as pool:
            pending = [pool.submit(request,offset,width) for width in range(43,47) for offset in (0,1)]
            for ready in as_completed(pending):
                out = ready.result()
                result.append(out)
                print({k:v for k,v in out.items() if k not in ('ranks','heads')},flush=True)
    output = dict(previous_sha256=sha256(previous).hexdigest(),
                  source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  config=dict(tests=TESTS,seconds=SECONDS,workers=6),
                  trials=sorted(result,key=lambda r:(r['offset'],r['cap'])))
    (HERE/'wider.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
