"""Independent audit of disjunctions via direct walks over equality equations."""
from pathlib import Path
from collections import defaultdict
import json,random
from hashlib import sha256
from pysat.card import CardEnc
from pysat.solvers import Solver
p=Path(__file__)
src=p.parent.parent/'data/corpus.json'
bound=p.with_name('shuffle_support_bound.json')
data=json.loads(src.read_bytes())['full']
d=json.loads(bound.read_bytes())
def valid(links,rows,win,where):
    adj=defaultdict(list);banned=defaultdict(set)
    def pt(k,i):return (k if i>where.get(k,999) else 'root',rows[k][i])
    def add(a,b,j):
        adj[a].append((b,j))
        adj[b].append((a,-j))
    for k,row in rows.items():
        for i in range(len(row)):
            if where.get(k)==i:add(('pin',0),pt(k,i),i)
            else:banned[pt(k,i)].add(i%83)
    for name,(a,i,b,j,n) in win.items():
        for t in range(int(name=='W1S'),n):add(pt(a,i+t),pt(b,j+t),j-i)
    for k,c in links:add((k,c),('root',c),0)
    visited=set()
    for x in adj:
        if x in visited:continue
        queue=[x];r={x:0}
        for u in queue:
            for v,delta in adj[u]:
                a=(r[u]+delta)%83
                if v not in r:r[v]=a;queue.append(v)
                if r[v]!=a:return False
        visited.update(queue)
        if len(set((a,r[a,c]) for a,c in r))!=len(r):return False
        if not any(all((v+s)%83 not in banned[y] and (y[0]!='pin' or (v+s)%83==0) for y,v in r.items()) for s in range(83)):return False
    return True
def moves(key):
    a,b=key['rows']
    rel=[b.index(i) for i in a]
    changed=sum(x!=i for i,x in enumerate(rel))
    visits=set();cycles=[]
    for i in range(83):
        if i not in visits:
            j=i;cycle=[]
            while j not in visits:
                cycle.append(j);visits.add(j);j=rel[j]
            if len(cycle)>1:cycles.append(cycle)
    return dict(changed=changed,swaps=sum(len(c)-1 for c in cycles),cycles=cycles)
def replay(key,rows,win,where):
    deck=key['deck']
    assert key['classes']==[1]+[0]*82 and key['rows'][0]==list(range(1,83))+[0]
    assert all(sorted(v)==list(range(83)) for v in [deck]+key['rows'])
    moveset=[[r.index(i) for i in range(83)] for r in key['rows']]
    inputs={};used=set()
    for k,row in rows.items():
        rank=[deck.index(i) for i in range(83)]
        for t,c in enumerate(row):
            h=rank[c]
            assert (h==0)==(where.get(k)==t)
            inputs[k,t]=h;used.add(h)
            rank=[moveset[int(h==0)][i] for i in rank]
    misses=[(name,t) for name,(a,i,b,j,n) in win.items() for t in range(n) if inputs[a,i+t]!=inputs[b,j+t]]
    assert misses==[('W1S',0)]
    return dict(used=len(used),replayed=len(inputs),misses=misses,**moves(key))
def main():
    where={'E2':25,'W4':21}
    win={'H1':('E2',39,'E2',74,32),'H3':('E4',68,'W4',71,34),'H5':('W1',29,'E2',34,28),'W1S':('W1',33,'W1',63,33),'H6':('W1',60,'E2',70,27)}
    assert valid([],data,win,where)
    assert all(not valid(cl,data,win,where) for cl in d['clauses'])
    cs=[[1+c+83*(k=='W4') for k,c in cl] for cl in d['clauses']]
    limit=int(d['bound'])-1
    top=166
    for start in [1,84]:
        enc=CardEnc.atmost(list(range(start,start+83)),limit,top_id=top)
        top=enc.nv;cs.extend(enc.clauses)
    with Solver(name='cadical195',bootstrap_with=cs) as s:assert s.solve() is False
    rng=random.Random(2095)
    for _ in range(30):
        deck=rng.sample(range(83),83)
        affected=rng.sample(range(83),rng.randrange(2,70))
        other=deck[:]
        for a,b in zip(affected,affected[1:]):other[a],other[b]=other[b],other[a]
        maps=[list(range(1,83))+[0],[deck.index(c) for c in other[1:]+other[:1]]]
        plants={};links=[];pairs={}
        for k,row in data.items():
            state=deck;plants[k]=[]
            for i in range(len(row)):
                h=0 if where.get(k)==i else rng.randrange(1,83)
                plants[k].append(state[h])
                if h in pairs:
                    a,t=pairs[h]
                    pairs[a,t,k,i]=None
                pairs[h]=k,i
                state=[state[v] for v in maps[int(h==0)]]
                if h==0:links.extend((k,c) for j,c in enumerate(deck) if (j-i)%83 not in affected)
        plant_win={x:(*x,1) for x in pairs if isinstance(x,tuple)}
        assert valid(links,plants,plant_win,where)
    print(limit+1,len(d['clauses']),flush=True)
    results={};files=[p,src,bound]
    for name in ['shuffle_two_reads','shuffle_min_move']:
        f=p.with_name(name+'.json')
        if not f.exists():continue
        files.append(f)
        key=json.loads(f.read_bytes())['key']
        results[name]=replay(key,data,win,where)
        print(name,results[name]['changed'],results[name]['swaps'],results[name]['used'])
    p.with_suffix('.json').write_text(json.dumps(dict(bounds=[limit+1,(limit+2)//2],results=results,controls=30,seed=2095,coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
