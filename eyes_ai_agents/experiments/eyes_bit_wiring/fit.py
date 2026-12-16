from pathlib import Path
import json,random,itertools
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
specs=[('E4',68,'W4',71,34),('W1',29,'E2',34,28),('E2',39,'E2',74,32)]
def getmaps():
    c=json.loads((ROOT/'data/corpus.json').read_text())
    assert sum(map(len,c['full'].values()))==1036
    edges=[]
    for n,s,m,t,l in specs:
        pairs=sorted(set(zip(c['full'][n][s:s+l],c['full'][m][t:t+l])))
        assert len(set(x for x,y in pairs))==len(pairs)==len(set(y for x,y in pairs))
        edges.append(pairs)
    return edges
def graph(maps):
    g={}
    for k,mp in enumerate(maps):
        for a,b in mp:
            g.setdefault(a,[]).append((b,k*2));g.setdefault(b,[]).append((a,k*2+1))
    comps=[];seen=set()
    for a in sorted(g):
        if a in seen:continue
        nodes=[a];seen.add(a);tree=[];loops=[]
        for x in nodes:
            for y,k in g[x]:
                if y not in seen:
                    seen.add(y);nodes.append(y);tree.append((x,k,y))
                else:loops.append((x,k,y))
        comps.append((nodes,tree,loops))
    return sorted(comps,key=lambda c:-len(c[0]))
def action(p,v):
    return sum(((v>>i)&1)<<j for i,j in enumerate(p))
def table(p):return [action(p,v) for v in range(256)]
def inverse(p):return [p.index(i) for i in range(len(p))]
def attempt(components,book,ps,limit):
    actions=[table(p) for perm in ps for p in [perm,inverse(perm)]]
    choices=[]
    for nodes,tree,loops in components:
        options=[]
        for v in book:
            chart={nodes[0]:v}
            for a,k,b in tree:chart[b]=actions[k][chart[a]]
            if len(set(chart.values()))<len(nodes):continue
            if any(actions[k][chart[a]]!=chart[b] for a,k,b in loops):continue
            used=sum(1<<val for val in chart.values())
            options.append((used,chart))
        if not options:return None
        choices.append(options)
    steps=0
    def pack(rest,used):
        nonlocal steps
        if not rest:return {}
        if steps>=limit:return None
        steps+=1
        available=[[o for o in choices[i] if not used&o[0]] for i in rest]
        pick=min(range(len(rest)),key=lambda j:len(available[j]))
        for taken,chart in available[pick]:
            result=pack(rest[:pick]+rest[pick+1:],used|taken)
            if result is not None:return {**chart,**result}
        return None
    return pack(list(range(len(choices))),0)
def main():
    maps=getmaps();comps=graph(maps[:2])
    rng=random.Random(102200);universe=set(range(256))
    # The two coordinate blocks carry six and two bits. Each weight layer is invariant.
    layers={}
    for v in sorted(universe):
        layers.setdefault(((v&63).bit_count(),(v>>6).bit_count()),[]).append(v)
    orders=list(layers)
    # Fixed search budget. For each trial choose a full invariant 83-word book,
    # requiring at least one layer capable of containing the 23-label component.
    selections=[]
    def choose(i,left,idx):
        if left==0:
            if any(len(layers[orders[j]])>=23 for j in idx):selections.append(idx)
            return
        if i==len(orders):return
        choose(i+1,left,idx)
        size=len(layers[orders[i]])
        if size<=left:choose(i+1,left-size,idx+[i])
    choose(0,83,[])
    for trial in range(2500):
        idx=rng.choice(selections)
        book=sorted(v for i in idx for v in layers[orders[i]])
        ps=[rng.sample(range(6),6)+rng.sample([6,7],2) for _ in range(2)]
        chart=attempt(comps,book,ps,3000)
        if chart is None:continue
        unused=iter(sorted(set(book)-set(chart.values())))
        full=[chart[i] if i in chart else next(unused) for i in range(83)]
        rec=dict(trial=trial,book=book,permutations=ps,chart=full,seed=102200)
        (HERE/'witness.json').write_text(json.dumps(rec,indent=2))
        print('eight-bit witness',trial,flush=True);return
    print('search cap reached',flush=True)
if __name__=='__main__':main()
