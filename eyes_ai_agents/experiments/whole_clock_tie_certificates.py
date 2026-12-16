import itertools,json
from collections import defaultdict,deque
from hashlib import sha256
from pathlib import Path
here=Path(__file__).parent
files=[here.parent/'data/corpus.json',here/'whole_clock_tied_trigger.json',Path(__file__)]
p=json.loads(files[0].read_bytes())['full']
key=json.loads(files[1].read_bytes())['results']['west_east']
h=key['heads'];R=set(key['readable']);events=[]
for name,row in p.items():
    root=key['roots'][name];assert sorted(root)==list(range(83));phase=0
    for t,c in enumerate(row):
        read=h[name][t]
        assert read in R and root[(read-phase)%83]==c
        phase+=6 if read==0 else 1
        if read==0:events.append((name,t))
assert events==[('E3',44),('W3',80)]
assert all((x+(6 if x==0 else 1))%83 not in R for x in R)
base=[('E5',i,'W4',i+1+(i>=66)) for i in range(33,99)]
def graph(ties):
    g=defaultdict(list)
    for a,t,b,u in ties:
        l=(a,p[a][t]);r=(b,p[b][u])
        g[l].append((r,t-u,[a,t,b,u]));g[r].append((l,u-t,[b,u,a,t]))
    return g
def paths(g,start):
    todo=deque([(start,0,[])]);seen={(start,0)}
    while todo:
        node,d,path=todo.popleft()
        yield node,d,path
        for other,inc,edge in g[node]:
            dest=other,(d+inc)%83
            if dest not in seen:
                seen.add(dest);todo.append((*dest,path+[edge]))
def conflict(ties,collision):
    g=graph(ties);best=None
    for start in list(g):
        for other,d,path in paths(g,start):
            if best and len(path)>=len(best['ties']):continue
            if collision:
                if start[0]==other[0] and start!=other and d==0:best=dict(labels=[start,other],ties=path)
            else:
                for t,c in enumerate(p[start[0]]):
                    if c!=start[1]:continue
                    for u,z in enumerate(p[other[0]]):
                        if z==other[1] and (d+u-t)%83 in (1,82):
                            best=dict(labels=[start,other],ties=path,reads=[t,u],difference=(d+u-t)%83);break
    return best
optional=[('E4',i,'W4',i+3) for i in range(68,102)]
omitted=[t for a,t,b,u in optional if h[a][t]!=h[b][u]]
individual={i:conflict(base+[('E4',i,'W4',i+3)],False) for i in omitted}
assert all(individual.values()) and len(omitted)==5
opening=[('E5',i,'W4',i) for i in range(1,21)]
certificate=conflict(base+opening,True)
assert certificate
print('opening',certificate, 'omissions',omitted)
print(individual)
assert all(h[a][t]==h[b][u] for a,t,b,u in base)
assert h['E2'][39:71]==h['E2'][74:106]
out=dict(omitted=omitted,individual=individual,opening_certificate=certificate,verified_cells=sum(map(len,p.values())),readable=len(R),events=events,coords='raw0, all nine panels, static independent origin verifier, per-tie shortest neighboring-read certificate versus base E5/W4 passage and shortest distinct-origin collision when adding early E5/W4 literal input ties. Each edge in oriented walk specifies panel/read index on each side. All exposed.',hashes={str(f.relative_to(here.parent)):sha256(f.read_bytes()).hexdigest() for f in files})
Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
