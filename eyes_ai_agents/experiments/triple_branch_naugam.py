"""Test the emitted-card support invariant of swap-then-cut on the minimum-edits fit."""
import itertools,json,hashlib,random
from collections import Counter
from pathlib import Path
import networkx as nx
from triple_branch_support import here,src,rows,gapfile,winner,groups,inspect
def edge_failure(sol,inv):
    gap=67
    tr=[rows['E4'][57:102],rows['W4'][59:67]+rows['W4'][68:105],rows['E5'][58:103]]
    edits=set(map(tuple,sol));epochs=[0]*3
    graph=nx.Graph()
    for j,vals in enumerate(zip(*tr)):
        if j==gap-59:epochs[1]+=1
        nodes=[]
        for p,c in enumerate(vals):
            if (j,p) in edits:continue
            ep=epochs[p]
            if ep and p in inv:
                c=inv[p].get(c,c)
                ep=0
            nodes.append((p,ep,c))
        for a,b in itertools.combinations(nodes,2):
            graph.add_edge(a,b,raw_e4=j+57)
        for p in range(3):
            if (j,p) in edits:epochs[p]+=1
    conflicts=[]
    for nodes in nx.connected_components(graph):
        for a,b in itertools.combinations(nodes,2):
            if a[:2]==b[:2]:
                path=nx.shortest_path(graph,a,b)
                conflicts.append(dict(path=path,e4_cells=[graph[u][v]['raw_e4'] for u,v in zip(path,path[1:])]))
    return min(conflicts,key=lambda r:len(r['path'])) if conflicts else None

def rooted_perms(e,actual):
    needed=set(e['must_move'])|{actual}
    for size in (3,4):
        if len(needed)>size:continue
        for extra in itertools.combinations(set(range(83))-needed,size-len(needed)):
            labels=sorted(needed|set(extra))
            for image in itertools.permutations(labels):
                h=dict(zip(labels,image))
                if any(h[x]==x or (size==4 and h[h[x]]!=x) for x in labels):continue
                if all(h.get(a,a)==b for a,b in e['arrows']):
                    yield {v:k for k,v in h.items()}
def check_update():
    rng=random.Random(1444)
    for _ in range(1000):
        deck=list(range(83));rng.shuffle(deck)
        p,q=rng.sample(range(83),2)
        d=rng.randrange(1,83);s=rng.randrange(83)
        def move(i):
            result=deck.copy()
            j=(i+d)%83
            result[i],result[j]=result[j],result[i]
            return result[-s:]+result[:-s] if s else result
        ref,actual=move(q),move(p)
        delta=dict(zip(ref,actual))
        moved=[a for a in delta if delta[a]!=a]
        assert deck[p] in moved and deck[q] in moved and len(moved) in (3,4)
        assert len(moved)==3 or all(delta[delta[a]]==a for a in moved)
check_update()
cases=[]
for sol in winner['solutions']:
    gs=groups(sol)
    opts={}
    for j,p in sol:
        name='E4' if p==0 else 'E5'
        actual=rows[name][(57 if p==0 else 58)+j]
        opts[p]=list(rooted_perms(inspect(gs,p),actual))
    survived=0;cert=None
    for a,b in itertools.product(opts[0],opts[2]):
        fail=edge_failure(sol,{0:a,2:b})
        if fail is None:survived+=1
        else:cert=fail
    cases.append(dict(sol=sol,rooted_choices=[len(opts[p]) for p in (0,2)],survived=survived,certificate=cert))
example=edge_failure([[10,0],[41,2]],{0:{26:78,78:26,38:62,62:38}})
print('total',sum(x['survived'] for x in cases),'pairs',sum(x['rooted_choices'][0]*x['rooted_choices'][1] for x in cases),'example',example)
(here/'triple_branch_naugam.json').write_text(json.dumps(dict(cases=cases,example=example,coords='raw0 E4[57:102) E5[58:103) W4[59:105); gap W4[67], two substitutions relative E4 57',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,gapfile,here/'triple_branch_support.py',Path(__file__))})))
