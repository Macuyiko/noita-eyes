"""Exact head-order recurrences and legal stable extraction on a moving blank."""
import itertools
import base
import logic

DEFAULT_WINDOWS=[('E2',40,71,'E2',75),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def edges_and_maps(rows,n,windows):
    count=len(list(itertools.combinations(range(n),3)));edges={}
    for name,row in rows.items():
        location=list(range(1,count));blank=0;path=[]
        for c in row:
            target=location[c];path.append((blank,target));location[c],blank=blank,target
        edges[name]=path
    maps=[]
    for a,s,e,b,t in windows:
        pairs=[(x,y) for k in range(e-s) for x,y in zip(edges[a][s+k],edges[b][t+k])];mapping=dict(pairs)
        assert all(mapping[x]==y for x,y in pairs) and len(set(mapping.values()))==len(mapping)
        maps.append(mapping)
    return edges,maps


def build(rows,last,n=9,windows=None,fixed_chart=None,fixed_head=None,legal=True):
    windows=DEFAULT_WINDOWS if windows is None else windows;edges,maps=edges_and_maps(rows,n,windows)
    m=base.build(n,maps,last,fixed_chart);clauses=m['clauses'];pairs=list(itertools.combinations(range(n),2));pair_index={p:i for i,p in enumerate(pairs)}
    def var():m['top']+=1;return m['top']
    def one(row):
        clauses.append(row[:])
        if len(row)<2:return
        prefix=[var() for _ in row[:-1]];m['counters'].extend((v,row[:i+1]) for i,v in enumerate(prefix))
        clauses.append([-row[0],prefix[0]])
        for i in range(1,len(row)-1):clauses.extend([[-row[i],prefix[i]],[-prefix[i-1],prefix[i]],[-row[i],-prefix[i-1]]])
        clauses.append([-row[-1],-prefix[-1]])
    positions=[[var() for _ in range(n)] for _ in range(n)]
    for row in positions:one(row)
    for i in range(n):one([positions[c][i] for c in range(n)])
    for c in range(n):
        for i in range(n):
            if (c<3)!=(i<3):clauses.append([-positions[c][i]])
    if fixed_head is not None:
        for i,c in enumerate(fixed_head):clauses.append([positions[c][i]])
    initial=[]
    for a,b in pairs:
        order=var();initial.append(order)
        if a<3<=b:clauses.append([order]);continue
        domain=range(3) if a<3 else range(3,n)
        for i in domain:
            for j in domain:
                if i!=j:clauses.append([-positions[a][i],-positions[b][j],order if i<j else -order])
    states={};witnesses={}
    for panel,row in rows.items():
        timeline=[initial];cell_witness=[]
        for u,v in edges[panel]:
            before=timeline[-1];after=[];changes=[]
            for k,(a,b) in enumerate(pairs):
                current=var();after.append(current)
                clauses.extend(logic.update_clauses(m['bits'][v][a],m['bits'][v][b],before[k],current))
                if legal:
                    w=var();changes.append(w)
                    clauses.extend(logic.legality_witness(m['bits'][u][a],m['bits'][u][b],before[k],current,w))
            if legal:clauses.append(changes)
            timeline.append(after);cell_witness.append(changes)
        states[panel]=timeline;witnesses[panel]=cell_witness
    def order(state,a,b):return state[pair_index[a,b]] if a<b else -state[pair_index[b,a]]
    for j,(a,s,e,b,t) in enumerate(windows):
        left,right=states[a][s],states[b][t]
        for k,(x,y) in enumerate(pairs):
            if j==len(windows)-1:
                image=order(right,last[x],last[y]);clauses.extend([[-left[k],image],[left[k],-image]])
            else:
                g=m['generators'][j]
                for c in range(n):
                    for d in range(n):
                        if c==d:continue
                        image=order(right,c,d)
                        clauses.extend([[-g[x][c],-g[y][d],-left[k],image],[-g[x][c],-g[y][d],left[k],-image]])
    m.update(rows=rows,windows=windows,edges=edges,maps=maps,last=last,positions=positions,initial_orders=initial,
             states=states,witnesses=witnesses,pairs=pairs,legal=legal)
    return m


def complete_assignment(m,chart,actions,head0):
    old=base.assignment(m,chart,actions);values=[False]+[lit>0 for lit in old]
    for i,c in enumerate(head0):values[m['positions'][c][i]]=True
    initial_pos={c:i for i,c in enumerate(head0)}
    for v,(a,b) in zip(m['initial_orders'],m['pairs']):values[v]=initial_pos[a]<initial_pos[b]
    for panel,path in m['edges'].items():
        head=list(head0)
        for t,(u,v) in enumerate(path):
            target=chart[v];prior={c:i for i,c in enumerate(head)}
            head=[c for c in head if target>>c&1]+[c for c in head if not target>>c&1];after={c:i for i,c in enumerate(head)}
            for k,(a,b) in enumerate(m['pairs']):
                values[m['states'][panel][t+1][k]]=after[a]<after[b]
                if m['legal']:
                    values[m['witnesses'][panel][t][k]]=bool(((chart[u]>>a)&1)==((chart[u]>>b)&1) and (prior[a]<prior[b])!=(after[a]<after[b]))
    for v,prefix in m['counters']:values[v]=any(values[x] for x in prefix)
    return [i if values[i] else -i for i in range(1,len(values))]


def decode(m,assignment):
    true=set(assignment);chart=[]
    for row in m['q']:
        selected=[i for i,v in enumerate(row) if v in true];assert len(selected)==1;chart.append(m['masks'][selected[0]])
    head=[None]*m['n']
    for c,row in enumerate(m['positions']):
        selected=[i for i,v in enumerate(row) if v in true];assert len(selected)==1;head[selected[0]]=c
    actions=[]
    for g in m['generators']:
        p=[]
        for row in g:
            selected=[i for i,v in enumerate(row) if v in true];assert len(selected)==1;p.append(selected[0])
        actions.append(p)
    actions.append(m['last']);return chart,actions,head
