from fork_insert_pair import fixed,implied,data,setup,source
from pathlib import Path
from itertools import product,combinations
from collections import Counter,defaultdict
import hashlib,json,random
P=Path(__file__)
west=[(u,v) for u,v in setup(data)[0].values() if u[0] in ('W1','E2')]
assert len(west)==47
allties=fixed+west
def screen(rows,times,ties=allties,bad=(('E4',28),('E5',30)),root=True):
    # Rank of a label at entry to each segment, shared until first exceptional read.
    g=defaultdict(list);used=defaultdict(list)
    def loc(k,i):
        t=times[k];a=t if i>t else 0
        return ((a if root else (k,a),rows[k][i]),i-1-a)
    def eq(x,y,d=0):
        a,i=x;b,j=y
        g[a].append((b,j-i+d));g[b].append((a,i-j-d))
    for u,v in ties:
        if u[0] in times and v[0] in times:
            if (times[u[0]]==u[1])!=(times[v[0]]==v[1]):return 'tie'
            eq(loc(*u),loc(*v))
    for k,t in times.items():
        if t<len(rows[k]):
            eq(('zero',0),loc(k,t))
            eq(('q',0),((t if root else (k,t),rows[k][t]),0))
        for i in range(1,len(rows[k])):
            x,u=loc(k,i)
            if t!=i:used[x].append(u)
    for u,x in zip(bad,['A','B']):
        if u[0] in times:eq((x,0),loc(*u))
    if bad[0][0] in times and times[bad[0][0]]==bad[0][1]:
        eq(('A',0),('zero',0));eq(('q',0),('B',0))
    else:eq(('A',0),('B',0),-1)
    edges=[]
    for k,t in times.items():
        if t>=len(rows[k]):continue
        for c in range(83):
            edges.append((((0,c),t-1),((t,c),0)))
    for pair in edges:
        for x,_ in pair:g[x]
    while True:
        merge=None;seen=set();coords={}
        for start in ['zero','q','A','B']+list(used)+list(g):
            if start in seen:continue
            pos={start:0};q=[start]
            for x in q:
                for y,d in g.get(x,()):
                    v=(pos[x]+d)%83
                    if y not in pos:pos[y]=v;q.append(y)
                    elif pos[y]!=v:return 'cycle'
            seen.update(pos)
            coords.update({x:(start,d) for x,d in pos.items()})
            taken=set();heads=set()
            for x,a in pos.items():
                if isinstance(x,str):continue
                if (x[0],a) in taken:return 'collision'
                taken.add((x[0],a))
                heads.update((a-u)%83 for u in used.get(x,()))
            z=pos.get('zero')
            if z in heads:return 'extra'
            if z!=None:heads.add(z)
            if 'q' in pos and pos['q'] in heads:
                if times[bad[0][0]]!=bad[0][1] or ('A' in pos and pos['A']!=z):return 'q'
                if 'A' not in pos:merge=(start,z)
            unsafe=[v for v in heads if v!=z and (v-1)%83 in heads]
            if len(unsafe)>1:return 'two'
            if unsafe:
                if 'A' in pos and pos['A']!=unsafe[0]:return 'other'
                if 'A' not in pos:merge=(start,unsafe[0])
        if merge is None:
            def at(x):
                root,v=coords[x[0]]
                return root,(v-x[1])%83
            changed=False
            for j in (0,1):
                lookup={}
                for pair in edges:
                    src=at(pair[j]);dest=pair[1-j]
                    match=lookup.setdefault(src,dest)
                    if at(match)!=at(dest):
                        eq(match,dest)
                        changed=True
            if not changed:return 'open'
            continue
        eq(('A',0),(merge[0],0),-merge[1])
def controls():
    rng=random.Random(2120)
    for _ in range(25):
        r=list(range(83));h=set(range(0,72,2))|{71}
        z0=rng.sample(r,83);p=rng.sample(r,83)
        while p.index(0) in h:rng.shuffle(p)
        ts={};rows={};reads=defaultdict(list)
        for k in data:
            t=ts[k]=rng.randrange(1,len(data[k])+1)
            rows[k]=[0];z=z0;prev=None
            for i in range(1,len(data[k])):
                a=0 if i==t else rng.choice(sorted(h-{0}-({70} if prev==71 else set())))
                reads[a].append((k,i));prev=a;rows[k].append(z[a])
                z=z[1:]+z[:1] if a else [z[j] for j in p]
        ties=[(a[0],v) for a in reads.values() for v in a[1:]]
        assert screen(rows,ts,ties,(reads[71][0],reads[70][0]))=='open'
    for k in ('sync','pair'):
        key=json.loads(P.with_name('fork_insert_'+k+'.json').read_text())['win']
        ts=dict(zip(['E4','W4','E5'],key['times']))
        assert screen(data,ts,allties+implied)=='open'
from concurrent.futures import ProcessPoolExecutor
def check(ts):
    return screen(data,ts,allties+implied)
if __name__=='__main__':
    entries=json.loads(P.with_name('fork_insert_missing_check.json').read_text())[-1]
    with ProcessPoolExecutor(8) as pool:
        ok=[r for r,status in zip(entries,pool.map(check,entries,chunksize=20)) if status=='open']
    print(len(ok),sorted(set(x['W1'] for x in ok)),sorted(set(x['E2'] for x in ok)))
    P.with_suffix('.json').write_text(json.dumps(ok))
