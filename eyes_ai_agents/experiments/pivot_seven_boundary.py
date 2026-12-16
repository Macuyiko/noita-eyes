"""Locate the earliest common prefix eliminating every seven-edge layout."""
import json
import hashlib
from concurrent.futures import ProcessPoolExecutor
from pivot_seven_extension import HERE,ROOT,check

def main():
    src=ROOT/'data/corpus.json'
    src10=HERE/'pivot_seven_extension.json'
    rows=list(json.loads(src.read_bytes())['full'].values())
    cases=json.loads(src10.read_bytes())['results']
    assert len(cases)==28 and all(r['status']=='exhausted' for r in cases)
    active=[(r['edges'],r['n']) for r in cases]
    history=[]
    for length in (7,8,9):
        with ProcessPoolExecutor(max_workers=10) as pool:
            fits=list(pool.map(check,[(edges,n,[r[:length] for r in rows],30000000) for edges,n in active]))
        assert all(r['status']!='capped' for r in fits)
        history.append(dict(length=length,cases=fits))
        active=[(r['edges'],r['n']) for r in fits if r['status']=='physical replay']
        print(length,len(active),flush=True)
        if not active:break
    paths=[src,src10,HERE/'pivot_seven_extension.py',HERE/'pivot_seven_branches.py',HERE/'pivot_seven_openings.py',HERE/'pivot_seven_boundary.py']
    (HERE/'pivot_seven_boundary.json').write_text(json.dumps(dict(history=history,coords='raw0 all nine ordinary headers; retrospective',
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})))

if __name__=='__main__':main()
