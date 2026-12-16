"""First appearances are invariant to any relabeling confined to emitted symbols."""
import json,hashlib,random,itertools
from collections import Counter,defaultdict
from pathlib import Path
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
WINDOWS={'H1':('E2',39,'E2',74,32),'H3':('E4',68,'W4',71,34),'H5':('W1',29,'E2',34,28),'W1S':('W1',33,'W1',63,33),'H6':('W1',60,'E2',70,27)}
def ties(data):
    out=[]
    for k,(a,s,b,t,n) in WINDOWS.items():
        ps=list(zip(data[a][s:s+n],data[b][t:t+n]))
        for j,p in enumerate(ps):out.append(((a,s+j),(b,t+j),k,ps.count(p)>1))
    return out
def admissible(data,h):
    result={}
    for a,row in data.items():
        seen=set()
        for i in range(h,len(row)):
            x=row[i]
            result[a,i]=frozenset(seen) if x in seen else frozenset([x])
            seen.add(x)
    return result
def components(edges):
    groups={}
    for u,v,*_ in edges:
        g=groups.get(u,{u})|groups.get(v,{v})
        for x in g:groups[x]=g
    return [sorted(g) for k,g in groups.items() if k==min(g)]
def test(edges,dom,period):
    # For equal inputs at same phase separated by d periods, the unmodified
    # symbols differ by h^d, for the same permutation h in the initial label coordinates.
    links=defaultdict(list)
    for g in components(edges):
        for u,v in itertools.combinations(g,2):
            if (v[1]-u[1])%period:continue
            d=(v[1]-u[1])//period
            links[d].append((u,v))
            links[-d].append((v,u))
    # Compose known powers as partial functions, including negative powers.
    known={(x,0):x for x in range(83)}
    for d,ls in links.items():
        for u,v in ls:
            if len(dom[u])==len(dom[v])==1:
                x,y=next(iter(dom[u])),next(iter(dom[v]))
                if known.get((x,d),y)!=y:return False
                known[x,d]=y
    limit=100//period
    graph=defaultdict(list)
    for (x,d),y in known.items():
        if d:graph[x].append((d,y))
    for src in graph:
        visit={0:src};todo=[0]
        for t in todo:
            for d,y in graph[visit[t]]:
                z=t+d
                if abs(z)>limit:continue
                if z in visit:
                    if visit[z]!=y:return False
                else:visit[z]=y;todo.append(z)
        for t,y in visit.items():known[src,t]=y
    for d,ls in links.items():
        for u,v in ls:
            if all((x,d) in known and known[x,d] not in dom[v] for x in dom[u]):return False
    return True
def probe(data,h,edges,period):
    d=admissible(data,h)
    def ok(e):return test(e,d,period)
    weak=[e for e in edges if e[3]]
    out=dict(weak=ok(weak),full=ok(edges))
    if not out['full']:
        out['single_repairs']=[e for j,e in enumerate(edges) if ok(edges[:j]+edges[j+1:])]
        core=edges[:]
        for e in edges:
            if e in core and not ok([x for x in core if x!=e]):core.remove(e)
        out['core']=core
    return out
def masked(data,h,edges,period):
    result=[]
    for x in range(83):
        rows={k:v[:] for k,v in data.items()};rows['W1'][85]=x
        if test(edges,admissible(rows,h),period):result.append(x)
    return result
def main():
    data=json.loads(C.read_bytes())['full'];edges=ties(data)
    focus=[e for e in edges if e[0] in [('W1',55),('W1',34),('W1',64),('E2',40)] and (e[2]=='W1S' or e[0]==('W1',55) or e[2]=='H1')]
    assert len(focus)==5
    results=[]
    for h,per in itertools.product((0,1),(1,5)):
        out=probe(data,h,edges,per)
        out.update(h=h,period=per,mask=masked(data,h,edges,per),small=masked(data,h,focus,per))
        results.append(out)
        print(h,per,out['weak'],out['full'],len(out.get('single_repairs',[])),out.get('core'),out['mask'],out['small'])
    P.with_suffix('.json').write_text(json.dumps(dict(results=results,focus=focus)))
if __name__=='__main__':main()
