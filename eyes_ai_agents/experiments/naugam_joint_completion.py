"""Exact next-symbol support over every starting deck realizing a fitted prefix tape."""
from pathlib import Path
import json,hashlib,math
from collections import Counter
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'; fitted=here/'naugam_joint_opening.json'
rows=json.loads(src.read_bytes())['full']
artifact=json.loads(fitted.read_bytes())
lens=artifact['lengths'];names=artifact['names']
def support(root,streams,d,s):
    # Fixed heads fix the entire positional schedule. Each read pins a single
    # initial slot. Relabeling every other slot preserves these exact tapes.
    pinned={};next_reads={}
    for (name,row),length in zip(streams.items(),lens):
        deck=root.copy();slots=list(range(83))
        for c in row[:length]:
            i=deck.index(c);assert i<37
            assert pinned.setdefault(slots[i],c)==c
            j=(i+d)%83
            for x in (deck,slots):
                x[i],x[j]=x[j],x[i]
                x[:]=x[-s:]+x[:-s]
        next_reads[name]=slots[:37]
    unseen=set(range(83))-set(pinned.values())
    fixed_fail=[];allowed={}
    options={}
    for (name,row),l in zip(streams.items(),lens):
        reach=next_reads[name]
        free=set(reach)-set(pinned)
        labels={pinned[i] for i in reach if i in pinned}
        if free:labels.update(unseen)
        allowed[name]=sorted(labels)
        c=row[l]
        if c not in labels:fixed_fail.append(name)
        if c in unseen:
            options[c]=options.get(c,set(range(83))) & free
    # A single matching is needed for simultaneous admissions of novel labels.
    import networkx as nx
    g=nx.Graph()
    for c,cells in options.items():
        g.add_node(('label',c))
        g.add_edges_from((('label',c),('slot',h)) for h in cells)
    left={('label',c) for c in options}
    match=nx.bipartite.maximum_matching(g,top_nodes=left)
    return dict(pinned=len(pinned),free=len(unseen),completions=str(math.factorial(len(unseen))),
                allowed=allowed,impossible=fixed_fail,joint=not fixed_fail and all(v in match for v in left))
result=[]
for r in artifact['results']:
    if r['score']:continue
    streams=rows if r['tag']=='target' else dict(zip(names,artifact['plant']))
    x=support(r['root'],streams,r['D'],r['S'])
    result.append(dict(tag=r['tag'],seed=r['seed'],**x))
print([(r['tag'],r['free'],r['impossible'],r['joint']) for r in result])
print({n:sum(n in r['impossible'] for r in result if r['tag']=='target') for n in names})
(here/'naugam_joint_completion.json').write_text(json.dumps(dict(results=result,coords='raw0 exact one-cell lookahead after frozen prefix tapes, all target suffixes exposed',
    hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,fitted,Path(__file__))})))
