"""Screen all contiguous universally guarded Naugam widths for a nonzero affine header cut."""
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from naugam_relative_cuts import domains,match,trie

src=Path(__file__).resolve().parents[1]/'data/corpus.json'


@lru_cache(maxsize=1)
def data():
    full=json.loads(src.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    headers=[r[0] for r in full.values()]
    return headers,trie(rows),trie([r[:24] for r in rows])


def assess(case):
    width,d,slope=case
    headers,full,short=data()
    cuts=[slope*(h-headers[0])%83 for h in headers]
    s=(width-d)%83
    for label,tree in [('prefix',short),('full',full)]:
        if not match(domains(tree,cuts,83,d,s,width),83):
            return label
    return 'open'


if __name__=='__main__':
    headers,_,_=data()
    first={}
    jobs=[]
    for width in range(1,42):
        slopes={a:[x for x in range(width)
                   if all((x+a*(h-headers[0]))%83<width for h in headers)]
                for a in range(1,83)}
        first[width]={a:v for a,v in slopes.items() if v}
        for a in first[width]:
            jobs.extend((width,d,a) for d in range(1,83))
    with ProcessPoolExecutor(max_workers=6) as pool:
        answer=dict(zip(jobs,pool.map(assess,jobs,chunksize=4)))
    result={str(k):{a:{out:[d for d in range(1,83) if answer[k,d,a]==out]
                            for out in ('prefix','full','open')} for a in slopes}
            for k,slopes in first.items() if slopes}
    print({k:{a:len(r['open']) for a,r in slopes.items()} for k,slopes in result.items()})
    print('tested',len(jobs),'open',sum(r=='open' for r in answer.values()))
    paths=(src,Path(__file__),Path(__file__).with_name('naugam_relative_cuts.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(first_cell=first,results=result,
        coordinates='All raw[1,end), external numeric headers, common unknown slot permutation, h read from contiguous window. Nonzero D and header multiplier. Representative guard g=(D+S) mod83=1..41 by physical reflection; each representative tested at K=g, dominating smaller K for exclusion. Causal pair semantics assumed.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
