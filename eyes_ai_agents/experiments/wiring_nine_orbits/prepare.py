import ast
import itertools
import json
import random
from collections import Counter
from audit import HERE, getmaps, graph, digest

def wire(g, x):
    return sum(((x >> j) & 1) << target for j, target in enumerate(g))

def group(gens):
    identity = tuple(range(9))
    seen = {identity}
    elems = [identity]
    for a in elems:
        for b in gens:
            c = tuple(b[i] for i in a)
            if c not in seen:
                seen.add(c)
                elems.append(c)
    return elems

def emit(name, edges, actions):
    with (HERE / (name+'.txt')).open('w') as f:
        print(len(actions),len(actions[0]),len(edges),file=f)
        for row in actions:
            print(*row,file=f)
        for e in edges:
            print(*e,file=f)

def prepare():
    result=json.loads((HERE/'result.json').read_text())
    maps=getmaps()
    main=set(graph(maps)[0][0])
    edges=[(a,k,b) for k,m in enumerate(maps) for a,b in m if a in main]
    pairs=[[((a,c),(b,d)) for (a,b),(c,d) in itertools.permutations(m,2) if a in main and c in main] for m in maps]
    triple=next((x, sorted(b for a,b in row if a==x)) for row,_,_ in graph(pairs) for x,n in Counter(a for a,b in row).items() if n>=3)
    assert triple==(77,[22,26,40])
    eligible=[s for s in result['survivors'] if s['order']>=3*s['size']]
    small=min(s['order'] for s in eligible)
    candidates=[s for s in eligible if s['order']==small]
    assert len(candidates)==1
    s=candidates[0]
    line=[line for line in (HERE/'groups.txt').read_text().splitlines() if line.startswith('9|')][s['index']-1]
    elems=group(ast.literal_eval(line.split('|')[2]))
    assert len(elems)==s['order']
    remaining=set(range(512))
    tasknames=[]
    while remaining:
        anchor=min(remaining)
        orbit=sorted({wire(g,anchor) for g in elems})
        remaining.difference_update(orbit)
        if len(orbit)!=s['size']:continue
        ids={x:i for i,x in enumerate(orbit)}
        actions=[[ids[wire(g,x)] for x in orbit] for g in elems]
        name='target'+str(anchor)
        emit(name,edges,actions)
        tasknames.append(name)
        if len(tasknames)==1:
            rng=random.Random(1026)
            while True:
                key=rng.sample(range(len(elems)),3)
                reached=[0]
                for v in reached:
                    for k in key:
                        w=actions[k][v]
                        if w not in reached:reached.append(w)
                if len(reached)==len(orbit):break
            labels=rng.sample(range(83),len(orbit))
            keep=set(reached[:60])
            plant=[(labels[v],k,labels[actions[g][v]]) for k,g in enumerate(key) for v in sorted(keep) if actions[g][v] in keep]
            emit('plant',plant,actions)
            (HERE/'plant_key.json').write_text(json.dumps(dict(key=key,labels=labels,kept=sorted(keep))))
    (HERE/'cases.json').write_text(json.dumps(dict(targets=tasknames,stabilizer=triple,candidate=s,eligible=len(eligible)),indent=2))
if __name__=='__main__':prepare()
