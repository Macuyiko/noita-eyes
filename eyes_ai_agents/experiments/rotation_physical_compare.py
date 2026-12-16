"""Build physical local shuffle rows from a commuting diagram of label maps."""
from rotation_lower import *
from collections import defaultdict
from ortools.sat.python import cp_model
def relabel(data,windows):
    m=cp_model.CpModel()
    basis=[list(range(83))]
    for j in range(4):
        row=[m.new_int_var(0,82,f'{j}_{i}') for i in range(83)]
        m.add_all_different(row);basis.append(row)
    sides={'H5':(0,1),'W1S':(0,2),'H1':(1,3),'H6':(2,3),'H3':(0,4)}
    for key,(a,i,b,j,n) in windows.items():
        u,v=sides[key]
        for t in range(n):m.add(basis[u][data[a][i+t]]==basis[v][data[b][j+t]])
    s=cp_model.CpSolver();s.parameters.num_search_workers=8;s.parameters.max_time_in_seconds=10
    status=s.solve(m);print(s.status_name(status),flush=True)
    if status==cp_model.INFEASIBLE:return None
    assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    basis=[[s.value(x) for x in row] for row in basis]
    return {key:[basis[v].index(x) for x in basis[u]] for key,(u,v) in sides.items()}

def build(data,maps,rng,windows):
    graph=defaultdict(list);sites=set()
    for key,(a,i,b,j,n) in windows.items():
        f=maps[key];rev=[f.index(x) for x in range(83)]
        for t in range(n+1):
            x,y=(a,i+t),(b,j+t)
            graph[x].append((y,f));graph[y].append((x,rev))
            if t<n:sites.update((x,y))
    groups={v:i for i,v in enumerate(sorted(sites))}
    for a,i,b,j,n in windows.values():
        for t in range(n):
            u,v=groups[a,i+t],groups[b,j+t]
            groups={x:u if k==v else k for x,k in groups.items()}
    codes=sorted(set(groups.values()))
    heads={x:codes.index(c) for x,c in groups.items()}
    assert len(codes)<=83
    decks={};required={};ban=defaultdict(set);segments=[]
    for v in sorted(graph):
        if v in decks:continue
        rel={v:list(range(83))}
        q=[v]
        for x in q:
            for y,f in graph[x]:
                new=[f[c] for c in rel[x]]
                if y in rel:assert new==rel[y]
                else:rel[y]=new;q.append(y)
        d={}
        for x in q:
            if x in sites:
                c=rel[x].index(data[x[0]][x[1]])
                assert d.setdefault(heads[x],c)==c
        assert len(d)==len(set(d.values()))
        prev={}
        for x in q:
            k,i=x
            if (k,i-1) in sites:
                h=heads[k,i-1];c=rel[x].index(data[k][i-1])
                assert prev.setdefault(h,c)==c
        assert len(prev)==len(set(prev.values()))
        for a,c in prev.items():
            for b,w in d.items():
                if c==w:assert required.setdefault(a,b)==b
                else:ban[a].add(b)
        segments.append((q,rel,d,prev))
    from scipy.optimize import linear_sum_assignment
    import numpy as np
    costs=np.array([[int(b in ban[a] or required.get(a,b)!=b) for b in range(83)] for a in range(83)])
    aa,bb=linear_sum_assignment(costs)
    assert costs[aa,bb].sum()==0
    dst=list(map(int,bb))
    for q,rel,d,prev in segments:
        for a,c in prev.items():d[dst[a]]=c
        free=sorted(set(range(83))-set(d.values()))
        rng.shuffle(free)
        base=[d[j] if j in d else free.pop() for j in range(83)]
        for x in q:decks[x]=[rel[x][c] for c in base]
    rows={}
    for k,i in sorted(sites):
        d=decks[k,i]
        u=heads[k,i]
        p=[d.index(c) for c in decks[k,i+1]]
        if u in rows:assert rows[u]==p
        rows[u]=p
    print(len(rows),len(sites),flush=True)
    for h in range(83):
        if h not in rows:
            rows[h]=list(range(83))
            rows[h][h],rows[h][dst[h]]=dst[h],h
        assert rows[h][dst[h]]==h
    return rows,decks,heads,dst


def main():
    data=json.loads(CORPUS.read_bytes())['full']
    windows=WINDOWS.copy()
    windows['W1S']=('W1',34,'W1',64,32)
    assert relabel(data,WINDOWS) is None
    rng=random.Random(2092)
    for trial in range(20):
        maps=relabel(data,windows)
        try:
            rows,decks,heads,dst=build(data,maps,rng,windows)
            break
        except AssertionError:continue
    else:raise ValueError
    roots={};inputs={}
    for k,row in data.items():
        start=min((t for a,t in heads if a==k),default=1)
        deck=decks.get((k,start),rng.sample(range(83),83))
        for t in range(start-1,0,-1):
            h=dst.index(deck.index(row[t]))
            deck=[deck[rows[h].index(i)] for i in range(83)]
        roots[k]=deck
        inputs[k]=[None]
        for t,c in enumerate(row[1:],1):
            h=deck.index(c)
            if (k,t) in heads:assert heads[k,t]==h
            inputs[k].append(h)
            deck=[deck[i] for i in rows[h]]
    weak,opt=setup(data)
    failed=[key for key,((a,i),(b,j)) in (weak|opt).items() if inputs[a][i]!=inputs[b][j]]
    print(failed)
    assert failed==[('W1S',0)]
    p=Path(__file__)
    key=dict(roots=roots,rows=[rows[j] for j in range(83)])
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2092,coordinates='raw zero-based header-inclusive common row table private raw1 decks',windows=WINDOWS,key=key,key_hash=sha256(json.dumps(key).encode()).hexdigest(),inputs=inputs,failed=failed,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS,p.with_name('paperclip_three_distances.py'),p.with_name('rotation_lower.py')]}),indent=1))
if __name__=='__main__':main()
