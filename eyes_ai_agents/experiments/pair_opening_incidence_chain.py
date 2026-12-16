import itertools,json
from pathlib import Path
from hashlib import sha256
from pair_opening_incidence_bridge import maps,solve

src=Path('data/corpus.json');prior=Path('experiments/pair_static_second_break.json')
p=json.loads(src.read_bytes())['full']
w=json.loads(prior.read_bytes())['witnesses']
breaks={key for r in w for key in r['breaks']}
runs=maps(p,breaks)
chain=[(13,48),(17,21),(31,73),(63,67),(9,21),(13,49)]
evidence=[]
for u,v in zip(chain,chain[1:]):
    for i,run in enumerate(runs):
        found=next(((a,b) for a,b in itertools.combinations(run,2)
                    if {tuple(sorted((a[0],b[0]))),tuple(sorted((a[1],b[1])))}=={u,v}),None)
        if found:
            evidence.append(dict(run=i,reads=found));break
    else:raise AssertionError((u,v))
statuses={str(o):solve(list(p.values()),o,[[chain[0],chain[-1]]],30)['status'] for o in ((0,1),(0,2),(1,2),(3,5))}
print(statuses)
out=dict(chain=chain,evidence=evidence,statuses=statuses,excluded_columns=sorted(breaks),hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,prior,Path(__file__),Path(__file__).with_name('pair_opening_incidence_bridge.py'))})
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
