"""Evaluate the six-cell survivors on the next branch with free commands."""
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pivot_seven_branches import fit,HERE,ROOT,START,action


def check(job):
    edges,n,rows,budget=job
    try:out=fit(tuple(tuple(e) for e in edges),n,rows,budget)
    except TimeoutError as e:return dict(n=n,edges=edges,status='capped',nodes=int(e.args[0]))
    if 'chart' in out:
        assert len(set(tuple(sorted(h)) for h in out['header_edges'] if h))==n
        assert sum(v is None for v in out['chart'].values())+9-n<=5
        for row,h in zip(rows,out['header_edges']):
            st=action(START,h)[1] if h else START
            for c in row[1:]:
                pair=out['chart'][c]
                if pair is not None:st=dict(action(st,e) for e in edges)[pair]
        status='physical replay'
    else:status='exhausted'
    return dict(edges=edges,n=n,status=status,**out)


def main():
    src=ROOT/'data/corpus.json'
    prior=HERE/'pivot_seven_branches.json'
    full=json.loads(src.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    rows=[r[:10] for r in full.values()]
    assert len({tuple(r[1:]) for r in rows[:3]})==len({tuple(rows[i][1:]) for i in (4,6,7,8)})==1
    assert not {r[0] for r in rows}.intersection(c for r in rows for c in r[1:])
    cases=json.loads(prior.read_bytes())['results']
    jobs=[(r['edges'],n,rows,1000000) for r in cases for n in (4,5)]
    with ProcessPoolExecutor(max_workers=10) as pool:results=list(pool.map(check,jobs))
    capped=[i for i,r in enumerate(results) if r['status']=='capped']
    with ProcessPoolExecutor(max_workers=8) as pool:
        for i,r in zip(capped,pool.map(check,[(*jobs[i][:3],30000000) for i in capped])):results[i]=r
    from collections import Counter
    print(Counter((r['n'],r['status']) for r in results))
    paths=[src,prior,HERE/'pivot_seven_branches.py',HERE/'pivot_seven_openings.py',HERE/'pivot_seven_extension.py']
    (HERE/'pivot_seven_extension.json').write_text(json.dumps(dict(results=results,coords='all nine raw0:10 common reset; retrospective',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
