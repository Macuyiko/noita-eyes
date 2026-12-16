from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from run_cover import HERE, SECONDS, docker, replay, run, sets_for

WIDTHS = range(47,51)
TESTS = 2_000_000_000


def main():
    corpus = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    deck = json.loads(corpus)
    raw = [deck['full'][n] for n in deck['names']]
    assert len(raw)==9 and sum(map(len,raw))==1036
    earlier = (HERE/'wider.json').read_bytes()
    receipts = json.loads(earlier)['trials']
    assert len(receipts)==8 and all(r['status']=='NO' for r in receipts)
    source = (HERE/'cover.cpp').read_bytes()
    assert sha256(source).hexdigest()==json.loads((HERE/'result.json').read_bytes())['source_sha256']
    results = []
    with TemporaryDirectory(prefix='eyes-deep-heads-') as tmp:
        d = Path(tmp)
        (d/'cover.cpp').write_bytes(source)
        docker(d,'g++','-std=c++17','-O3','-Wall','cover.cpp','-o','cover')

        def query(offset,cap):
            q = d/f's{offset}_{cap}'
            q.mkdir()
            shutil.copyfile(d/'cover',q/'cover')
            rows = [row[offset:] for row in raw]
            results, given = run(q,[(sets_for(rows,83),cap)],mode=1,max_tests=TESTS)
            result = results[0]
            if result['status']=='FIT':
                result['key_sha256']=replay(rows,result)
            return dict(offset=offset,input_sha256=given,**result)

        with ThreadPoolExecutor(max_workers=6) as pool:
            tasks = [pool.submit(query,offset,cap) for cap in WIDTHS for offset in (0,1)]
            for complete in as_completed(tasks):
                q = complete.result()
                print({k:v for k,v in q.items() if k not in ('ranks','heads')},flush=True)
                results.append(q)
    output = dict(corpus_sha256=sha256(corpus).hexdigest(),prior_sha256=sha256(earlier).hexdigest(),
                  source_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  config=dict(seconds=SECONDS,tests=TESTS,workers=6),
                  trials=sorted(results,key=lambda q:(q['offset'],q['cap'])))
    (HERE/'stretch.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
