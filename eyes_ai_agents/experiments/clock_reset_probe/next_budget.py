from concurrent.futures import ProcessPoolExecutor, as_completed
from hashlib import sha256
import json
from pathlib import Path

from probe import HERE, NODES, SECONDS, task

CASES = [(p,start,cost) for p,cost in ((('E1','W1'),9),(('E4','W4'),10))
         for start in (0,1)]


def main():
    blob = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus = json.loads(blob)['full']
    assert sum(map(len,corpus.values()))==1036
    earlier = (HERE/'result.json').read_bytes()
    receipt = json.loads(earlier)
    assert receipt['corpus_sha256']==sha256(blob).hexdigest()
    assert receipt['code_sha256']==sha256((HERE/'probe.py').read_bytes()).hexdigest()
    assert all(not p['capped'] and not p['common'] and not p['phased_cycle'] for p in receipt['trials'])
    result = []
    with ProcessPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(task,(p,start,cost,[corpus[x][start:] for x in p]))
                   for p,start,cost in CASES]
        for future in as_completed(futures):
            r = future.result()
            result.append(r)
            print(r,flush=True)
    output = dict(prior_sha256=sha256(earlier).hexdigest(),
                  code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                  config=dict(nodes=NODES,seconds=SECONDS,workers=4),
                  trials=sorted(result,key=lambda r:(r['pair'],r['offset'])))
    (HERE/'next.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
