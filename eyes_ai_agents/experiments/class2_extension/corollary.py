"""Read-only exact source-lattice calculation for the post-run corollary."""
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
rawpath=ROOT/'data/corpus.json'
assert hashlib.sha256(rawpath.read_bytes()).hexdigest()=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
raw=json.loads(rawpath.read_text())['full']
assert sum(map(len,raw.values()))==1036


def det(a,b,c):
    return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])


def lattice(full):
    edges=[]
    adj={u:[] for u in range(83)}
    for j,(a,s,b,t,n) in enumerate([('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'W4',71,34)]):
        for k in range(n if full else 2*n//3):
            u,v=raw[a][s+k],raw[b][t+k]
            edges.append({'u':u,'v':v,'j':j,'source':[a,s+k,b,t+k]})
            adj[u].append((v,j,1));adj[v].append((u,j,-1))
    seen=set(); comps=[]
    for root in range(83):
        if root in seen:continue
        q={root:(0,0,0)};todo=[root]
        while todo:
            u=todo.pop()
            for v,j,s in reversed(adj[u]):
                if v not in q:
                    g=list(q[u]);g[j]+=s;q[v]=tuple(g);todo.append(v)
        seen.update(q)
        vectors=[]
        for k,e in enumerate(edges):
            if e['u'] in q:
                g=[q[e['u']][j]-q[e['v']][j]+int(j==e['j']) for j in range(3)]
                vectors.append({'source_edge':k,'vector':g})
        unique=sorted(set(tuple(v['vector']) for v in vectors)-{(0,0,0)})
        index=0
        for a,b,c in itertools.combinations(unique,3): index=math.gcd(index,abs(det(a,b,c)))
        comps.append({'vertices':sorted(q),'path_exponents':{str(k):v for k,v in q.items()},
                      'loop_vectors':vectors,'full_rank_lattice_index':index or None})
    return {'edges':edges,'components':comps}


out={s:lattice(s=='full') for s in ['prefix','full']}
for s,n,index in [('prefix',47,4),('full',68,1)]:
    c=max(out[s]['components'],key=lambda x:len(x['vertices']))
    assert len(c['vertices'])==n and c['full_rank_lattice_index']==index
report={'corpus_sha256':hashlib.sha256(rawpath.read_bytes()).hexdigest(),
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'theorem_sha256':hashlib.sha256((HERE/'NILPOTENT_COROLLARY.md').read_bytes()).hexdigest(),
        'phase':'post-run mathematical deduction; original N77 frozen experiment unchanged',
        'source_lattices':out,'conclusions':{'full':'no nilpotent generated action of finite class',
        'prefix':'no finite odd-order nilpotent generated action'},'solution_claim':False}
with (HERE/'results'/'corollary.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
print('PASS: full 68-label loop lattice index 1; prefix 47-label index 4. No solution claim.')
