"""Minimum number of distinct inputs in the repeated E2 word on fixed observed paths."""
import json,hashlib
import networkx as nx
from pysat.solvers import Solver
from rare_state_e2_refit import here,source,rows
from pathlib import Path
src=here/'rare_state_joint_key.json'
key=json.loads(src.read_bytes())['key']
word=key['decoded']['E2']
s=key['root']
trace=[]
for i,c in zip(word,rows['E2']):
    t=key['alphabet'][i]['advance'][s]
    trace.append((s,c,t))
    s=t
g=nx.Graph(zip(trace[39:71],trace[74:106]))
groups=list(nx.connected_components(g))
conf=nx.Graph()
conf.add_nodes_from(range(len(groups)))
for i,a in enumerate(groups):
    for j,b in enumerate(groups[:i]):
        if any(s==u or t==v for s,c,t in a for u,d,v in b):
            conf.add_edge(i,j)
clique=max(nx.find_cliques(conf),key=len)
for k in range(len(clique),len(groups)+1):
    def var(i,h):return 1+i*k+h
    with Solver(name='cadical195') as sat:
        for h,i in enumerate(clique):sat.add_clause([var(i,h)])
        for i in conf:sat.add_clause([var(i,h) for h in range(k)])
        for i,j in conf.edges:
            for h in range(k):sat.add_clause([-var(i,h),-var(j,h)])
        if sat.solve():
            model=set(sat.get_model())
            colors=[next(h for h in range(k) if var(i,h) in model) for i in conf]
            break
result=dict(partial_minimum=k,clique=len(clique),coloring=colors,coords='raw0 fixed E2 paths [39,71) and [74,106); partial transition colors',
            hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,source,Path(__file__))})
(here/'rare_state_joint_diversity.json').write_text(json.dumps(result))
print(k,len(clique))
