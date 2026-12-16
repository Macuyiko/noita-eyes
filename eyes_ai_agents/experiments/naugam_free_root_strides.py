"""Extend the N1965 cuts to every invertible affine arrangement of the root slots."""
from hashlib import sha256
import json
from pathlib import Path
from naugam_free_root_cuts import replay, root, scan

if __name__=='__main__':
    src=root/'data/corpus.json'
    base=Path(__file__).with_name('naugam_joint_reunion_repair.json')
    key=json.loads(base.read_bytes())['result']['key']
    rows=json.loads(src.read_bytes())['full']
    pinned=set(rows['E1'][1:]+rows['W1'][1:])
    results={}
    for n,row in rows.items():
        if n in ('E1','W1'):
            continue
        out={m:scan(row[1:],key,pinned,83,33,8,41,m,100000) for m in range(1,83)}
        for m,v in out.items():
            used={j:c for j,c in enumerate(key) if c in pinned}
            used.update({j:c for c,j in v['example']['named'].items()})
            rest=iter(sorted(set(key)-set(used.values())))
            full=[used[j] if j in used else next(rest) for j in range(83)]
            assert replay(row[1:1+v['depth']],full,83,33,8,41,m,v['example']['cut'])==v['depth']
        results[n]=out
        print(n,max(v['depth'] for v in out.values()),sum(v['capped'] for v in out.values()))
    paths=(src,base,Path(__file__),Path(__file__).with_name('naugam_free_root_cuts.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='All raw[1,end), private per-panel stride and cut applied once to entry. Unknown names can vary independently across panels; frozen E1/W1 tapes.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
