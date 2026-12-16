from hashlib import sha256
import json
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

from run_cover import HERE, docker, run, sets_for


def main():
    blob = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    original = json.loads(blob)['full']
    assert sum(map(len,original.values()))==1036
    final = (HERE/'final.json').read_bytes()
    cfg = json.loads(final)
    assert cfg['corpus_sha256']==sha256(blob).hexdigest()
    assert any(r['kind']=='cover' and r['offset']==1 and r['cap']==52 and r['status']=='NO'
               for r in cfg['trials'])
    ordinary = sets_for([row[1:] for row in original.values()],83)
    rename = Random(1229013).sample(range(83),83)
    reflected = [[] for _ in range(83)]
    for c,times in enumerate(ordinary):
        reflected[rename[c]] = sorted({(-t)%83 for t in times})
    source=(HERE/'cover.cpp').read_bytes()
    assert sha256(source).hexdigest()==cfg['cpp_sha256']['cover.cpp']
    with TemporaryDirectory(prefix='eyes-head-rename-') as work:
        folder=Path(work)
        (folder/'cover.cpp').write_bytes(source)
        docker(folder,'g++','-std=c++17','-O3','-Wall','cover.cpp','-o','cover')
        check,input_hash = run(folder,[(reflected,52)],mode=1,
                               max_tests=cfg['config']['MAX_TESTS'],seconds=cfg['config']['RANK_SECONDS'])
    assert check[0]['status']!='FIT'
    out=dict(corpus_sha256=sha256(blob).hexdigest(),prior_sha256=sha256(final).hexdigest(),
             code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),map=rename,
             input_sha256=input_hash,result=check[0])
    print(out['result'],flush=True)
    (HERE/'rename.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
