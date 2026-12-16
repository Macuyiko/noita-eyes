import ast
import json
from prepare import HERE,getmaps,graph,wire

def make():
    result=json.loads((HERE/'result.json').read_text())
    classes=[v for v in (HERE/'groups.txt').read_text().splitlines() if v.startswith('9|')]
    maps=getmaps()
    main=set(graph(maps)[0][0])
    edges=[(a,k,b) for k,m in enumerate(maps) for a,b in m if a in main]
    with (HERE/'families.txt').open('w') as f:
        for s in result['survivors']:
            if s['order']<3*s['size']:continue
            gens=ast.literal_eval(classes[s['index']-1].split('|')[2])
            remaining=set(range(512))
            while remaining:
                anchor=min(remaining)
                orbit=[anchor]
                remaining.remove(anchor)
                for x in orbit:
                    for g in gens:
                        y=wire(g,x)
                        if y in remaining:
                            remaining.remove(y)
                            orbit.append(y)
                if len(orbit)!=s['size']:continue
                print(s['index'],s['order'],len(gens),len(orbit),len(edges),file=f)
                for g in gens:print(*g,file=f)
                print(*sorted(orbit),file=f)
                for e in edges:print(*e,file=f)
if __name__=='__main__':make()
