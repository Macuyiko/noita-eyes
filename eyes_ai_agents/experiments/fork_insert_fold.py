from fork_deadline_cost import *
from collections import defaultdict,Counter
from itertools import product
P=Path(__file__)
west=[(('E5',i),('W4',i+1+(i>=66))) for i in range(33,99)]
h3=[(a,b) for a,b in setup(data)[0].values() if a[0]=='E4']
def screen(rows,times,ties,mod=0):
    def loc(k,i):
        t=times[k]
        return ((t if i>t else 0,rows[k][i]),i-1-(t if i>t else 0))
    graph=defaultdict(list)
    def edge(a,b,d):
        graph[a].append((b,d));graph[b].append((a,-d))
    for (a,i),(b,j) in ties:
        if (times[a]==i)!=(times[b]==j):return 'tie'
        x,u=loc(a,i);y,v=loc(b,j)
        edge(x,y,v-u)
    for k,t in times.items():
        if t>=len(rows[k]):continue
        edge('zero',loc(k,t)[0],t-1)
        edge('q',(t,rows[k][t]),0)
    used=defaultdict(set)
    for k,t in times.items():
        for i in range(1,len(rows[k])):
            x,u=loc(k,i)
            used[x].add((u,t==i))
    # Formal rank = R^(-d)(component origin). A cycle of equations
    # requires the period of the actual origin to divide their gcd.
    from math import gcd
    tedges=[(('zero',0),('q',0))]
    for k,t in times.items():
        if t>=len(rows[k]):continue
        for c in range(83):
            tedges.append((((0,c),1-t),((t,c),0)))
    nodes=set(used)|set(graph)|{'zero','q'}|{x for pair in tedges for x,_ in pair}
    while True:
        where={}
        def norm(i):return i%period if period else i
        for start in nodes:
            if start in where:continue
            pos={start:0};q=[start];period=mod
            for x in q:
                for y,d in graph.get(x,()):
                    v=pos[x]+d
                    if y not in pos:pos[y]=v;q.append(y)
                    elif pos[y]!=v:
                        period=gcd(period,v-pos[y])
                        if mod and period!=mod:return 'cycle'
            taken=set();heads=set()
            for x,a in pos.items():
                where[x]=(start,norm(a),period)
                if isinstance(x,str):continue
                if (x[0],norm(a)) in taken:return 'collision'
                taken.add((x[0],norm(a)))
                for u,trigger in used.get(x,()):
                    if not trigger:heads.add(norm(a-u))
            zero=norm(pos['zero']) if 'zero' in pos else None
            if zero!=None:
                if zero in heads:return 'extra'
                heads.add(zero)
            if 'q' in pos and norm(pos['q']) in heads:return 'return'
            if any(norm(v-1) in heads for v in heads if v!=zero):return 'adjacent'
        def at(x):
            u,v=x;a,d,m=where[u]
            return a,(d+v)%m if m else d+v
        more=False
        for side in [0,1]:
            seen={}
            for pair in tedges:
                key=at(pair[side]);out=pair[1-side]
                if key not in seen:seen[key]=out
                elif at(seen[key])!=at(out):
                    x,i=seen[key];y,j=out
                    edge(x,y,i-j)
                    more=True
        if not more:return 'open'
def controls():
    rng=random.Random(2119)
    for it in range(25):
        rows={};times={};reads=defaultdict(list)
        p=rng.sample(range(83),83);root=rng.sample(range(83),83)
        h=set(range(0,74,2))
        while p.index(0) in h:rng.shuffle(p)
        for k in ['E5','W4','E4']:
            z=root;rows[k]=[-1];t=times[k]=rng.randrange(1,len(data[k])+1)
            for i in range(1,len(data[k])):
                a=0 if i==t else rng.choice(sorted(h-{0}))
                reads[a].append((k,i))
                rows[k].append(z[a])
                z=z[1:]+z[:1] if a else [z[j] for j in p]
        ties=[(l[0],y) for l in reads.values() for y in l[1:]]
        assert screen(rows,times,ties)=='open'
if __name__=='__main__':
    controls()
    out={};cnt=Counter();keep=[]
    for t,u in product(range(1,len(data['E5'])+1),range(1,len(data['W4'])+1)):
        why=screen(data,{'E5':t,'W4':u},west)
        cnt[why]+=1
        if why=='open':keep.append((t,u))
    print(cnt,keep[:10],flush=True)
    out['west']=dict(counts=cnt,keep=keep)
    cnt=Counter();left=[]
    for t,u in keep:
        for j in range(1,len(data['E4'])+1):
            why=screen(data,{'E5':t,'W4':u,'E4':j},west+h3)
            cnt[why]+=1
            if why=='open':left.append((t,u,j))
    print(cnt,left[:10],flush=True)
    out['joint']=dict(counts=cnt,keep=left)
    print([sorted(set(z)) for z in zip(*left)],flush=True)
    tight=[(t,u,j) for t,u,j in left if screen(data,{'E5':t,'W4':u,'E4':j},west+h3,83)=='open']
    out['cycle83']=tight
    print(len(tight),[sorted(set(z)) for z in zip(*tight)],flush=True)
    files=[P,CORPUS,P.with_name('rotation_lower.py'),P.with_name('paperclip_three_distances.py'),P.with_name('fork_deadline_cost.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(results=out,seed=2119,controls=25,coordinates='raw zero-based header inclusive. raw1 common reset, length sentinel for no trigger. E5 W4 E4',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
