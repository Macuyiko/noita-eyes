"""Compare forced relative-chart movements for all minimum branch placements."""
from collections import defaultdict,Counter
from pathlib import Path
import hashlib,json,itertools
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
gapfile=here/'triple_branch_gap.json'
rows=json.loads(src.read_bytes())['full']
winner,=[r for r in json.loads(gapfile.read_bytes())['results'] if r['minimum'] is not None]
def groups(sol,a=57,b=102):
    gap=winner['w4_omitted']
    tr=[rows['E4'][a:b],rows['W4'][a+2:gap]+rows['W4'][gap+1:b+3],rows['E5'][a+1:b+1]]
    edits={(j+57-a,p) for j,p in sol}
    parent={}
    def root(x):
        parent.setdefault(x,x)
        while x!=parent[x]:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    ep=[0]*3
    for j,col in enumerate(zip(*tr)):
        if j==gap-a-2:ep[1]+=1
        nodes=[(p,ep[p],c) for p,c in enumerate(col) if (j,p) not in edits]
        for x in nodes:parent[root(x)]=root(nodes[0])
        for p in range(3):
            if (j,p) in edits:ep[p]+=1
    return {x:root(x) for x in list(parent)}
def inspect(gs,p):
    before={v:x[2] for x,v in gs.items() if x[:2]==(p,0)}
    after={v:x[2] for x,v in gs.items() if x[:2]==(p,1)}
    edges={before[v]:after[v] for v in before.keys()&after.keys()}
    forced={s for ab in edges.items() if ab[0]!=ab[1] for s in ab}
    # Same label on two faces cannot be fixed if its latent classes are
    # independently known distinct by appearing at different slots of any chart.
    charts=defaultdict(set)
    for (panel,epoch,c),v in gs.items():charts[panel,epoch].add(v)
    for c in set(before.values()) & set(after.values()):
        v,w=gs[p,0,c],gs[p,1,c]
        if v!=w and any(v in vs and w in vs for vs in charts.values()):forced.add(c)
    return dict(arrows=sorted(edges.items()),must_move=sorted(forced))
if __name__=='__main__':
    cases=[]
    for sol in winner['solutions']:
        gs=groups(sol)
        cases.append(dict(sol=sol,events=[inspect(gs,p) for p in range(3)]))
    print(Counter(tuple(len(e['must_move']) for e in r['events']) for r in cases))
    (here/'triple_branch_support.json').write_text(json.dumps(dict(results=cases,coords='N1443 fitted 45 aligned cells raw0; event order E4 W4 E5',
      hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,gapfile,Path(__file__))})))
