import ast,json,itertools
from functools import reduce
from operator import or_
from pathlib import Path
from hashlib import sha256
from pair_static_header_bridge import solve,forward_verify

src=Path('data/corpus.json');prior=Path('experiments/five_auxiliary_split.json')
p=json.loads(src.read_bytes())['full'];rows=list(p.values())
cols=json.loads(prior.read_bytes())['columns']
cost=[sum(1<<j for j,c in enumerate(cols.values()) if i in c and len(set(c))>1) for i in range(83)]
cheap=[i for i in range(83) if cost[i].bit_count()<=2]
visible={c for r in rows for c in r[:7]}
cases={};out=[];counts=[0,0,0]
previous=Path('experiments/pair_static_header_bridge.json')
for k,result in json.loads(previous.read_bytes())['results'].items():
    q,n,group=ast.literal_eval(k)
    if n==6 and len(group)==7 and result['status'] in ('sat','unsat'):
        cases[tuple(sorted(set(q)&visible)),group]=(q,result)
for q in itertools.combinations(cheap,5):
    m=reduce(or_,[cost[c] for c in q])
    if m.bit_count()>2:continue
    counts[m.bit_count()]+=1
    for omit in ((0,1),(0,2),(1,2),(3,5)):
        group=tuple(i for i in range(9) if i not in omit)
        outputs={rows[j][6] for j in group}
        if len(outputs)>1 and outputs.intersection(q):continue
        sig=(tuple(sorted(set(q)&visible)),group)
        if sig not in cases:cases[sig]=(q,solve(rows,set(q),6,group))
        orig,r=cases[sig]
        assert r['status']!='unknown'
        if r['status']=='sat':
            chart=r['chart'].copy()
            for a,b in zip(sorted(set(orig)-set(q)),sorted(set(q)-set(orig))):
                chart[a],chart[b]=chart[b],chart[a]
            streams=forward_verify(rows,chart,6,group)
            assert set(q)=={i for i,v in enumerate(chart) if v>=8192}
            out.append(dict(q=q,omit=[list(p)[j] for j in omit],breaks=[k for j,k in enumerate(cols) if (m>>j)&1],chart=chart,streams=streams))
print(counts,len(out),len({tuple(r['q']) for r in out}),{tuple(r['omit']) for r in out})
report=dict(counts=counts,witnesses=out,cases=[dict(sig=k,origin=v[0],status=v[1]['status']) for k,v in cases.items()],
            scope='Raw0. Five static labels, exact auxiliary constraints of 98 exposed columns only; common first5 and 7 same inputs at sixth under N2035. Complete within two late column breaks.',
            hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,prior,previous,Path(__file__),Path(__file__).with_name('pair_static_header_bridge.py'),Path('experiments/pair_header_nine_openings.json'))})
Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))
