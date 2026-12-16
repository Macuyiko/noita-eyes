"""Find the smallest number of full matching colors covering the tied E2 edges."""
from rare_state_joint_color import here,source,rows,PERMS
from pysat.formula import IDPool
from pysat.card import CardEnc
from pysat.solvers import Solver
import networkx as nx
import hashlib,json
from pathlib import Path
src=here/'rare_state_joint.json'
record=json.loads(src.read_bytes())['results']['59']
tab=[{int(c):t for c,t in row.items()} for row in record['table']]
p=record['paths']['E2']
edges=list(zip(p,rows['E2']))
groups=list(nx.connected_components(nx.Graph(zip(edges[39:71],edges[74:106]))))
def solve(k):
    ids=IDPool()
    def v(i,s,c):return ids.id((i,s,c))
    with Solver(name='cadical195') as sat:
        def uniq(vs):
            sat.append_formula(CardEnc.atmost(vs,1,vpool=ids).clauses)
        for i in range(k):
            for s,row in enumerate(tab):
                vs=[v(i,s,c) for c in row]
                sat.add_clause(vs)
                uniq(vs)
            for t in range(6):
                uniq([v(i,s,c) for s,row in enumerate(tab) for c,u in row.items() if u==t])
        for s,row in enumerate(tab):
            for c in row:uniq([v(i,s,c) for i in range(k)])
        conf=nx.Graph()
        conf.add_nodes_from(range(len(groups)))
        for i,g in enumerate(groups):
            for j,h in enumerate(groups[:i]):
                if any(s==u or tab[s][c]==tab[u][d] for s,c in g for u,d in h):conf.add_edge(i,j)
        clique=max(nx.find_cliques(conf),key=len)
        for i,j in enumerate(clique):
            s,c=next(iter(groups[j]))
            sat.add_clause([v(i,s,c)])
        for g in groups:
            first,*rest=sorted(g)
            sat.add_clause([v(i,*first) for i in range(k)])
            for i in range(k):
                for s,c in rest:sat.add_clause([-v(i,*first),v(i,s,c)])
        sat.conf_budget(250000)
        ok=sat.solve_limited()
        if not ok:return dict(status='UNSAT' if ok is False else 'UNKNOWN')
        model=set(sat.get_model())
        table=[dict(row) for row in tab]
        abc=[]
        for i in range(59):
            if i<k:out=[next(c for c in row if v(i,s,c) in model) for s,row in enumerate(table)]
            else:
                perm=next(p for p in PERMS if all(t in row.values() for t,row in zip(p,table)))
                out=[next(c for c in row if row[c]==t) for t,row in zip(perm,table)]
            abc.append(dict(output=out,advance=[row.pop(c) for row,c in zip(table,out)]))
        root=record['paths']['E2'][0]
        decoded={}
        for name,row in rows.items():
            s=root
            word=[]
            for c in row:
                i,=[j for j,g in enumerate(abc) if g['output'][s]==c]
                word.append(i)
                s=abc[i]['advance'][s]
            for i,c in zip(reversed(word),reversed(row)):
                s=abc[i]['advance'].index(s)
                assert abc[i]['output'][s]==c
            assert s==root
            decoded[name]=word
        assert decoded['E2'][39:71]==decoded['E2'][74:106]
        assert len(set(decoded['E2'][39:71]))<=k
        for s in range(6):
            assert len({g['output'][s] for g in abc})==59
            for g in abc:
                assert sorted(g['advance'])==list(range(6))
                assert all(g['output'][s]!=h['output'][g['advance'][s]] for h in abc)
        return dict(status='SAT',root=root,alphabet=abc,decoded=decoded)
res={}
for k in range(14,32):
    res[k]=solve(k)
    print(k,res[k]['status'],flush=True)
    if res[k]['status']=='SAT':break
(here/'rare_state_joint_matching.json').write_text(json.dumps(dict(results=res,coords='full raw0; exposed; fixed joint59 table',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,source,Path(__file__))})))
