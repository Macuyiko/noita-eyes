from fork_insert_keys import *
import fork_insert_keys as phys
P=Path(__file__)
source=P.with_name('fork_insert_keys.json')
fixed=[(tuple(a),tuple(b)) for a,b in json.loads(source.read_text())['records'][1]['ties']]
implied=[(('E4',28),('E5',109)),(('E5',30),('E4',109))]
def ordinary_requirements(ts):
    # Assume both violations use A->A-1; return the needed heads relative to A.
    d={('E4',28):0,('E5',109):0,('E5',30):-1,('E4',109):-1}
    edges=defaultdict(list)
    for a,b in fixed:
        edges[a].append((b,0));edges[b].append((a,0))
    for k,t in zip(keys,ts):
        seen={}
        for i in range(1,len(data[k])):
            x=(i>t,data[k][i])
            if x in seen:
                j=seen[x]
                edges[k,i].append(((k,j),i-j));edges[k,j].append(((k,i),j-i))
            seen[x]=i
    todo=list(d)
    for u in todo:
        for y,dt in edges[u]:
            v=(d[u]+dt)%83
            if y not in d:d[y]=v;todo.append(y)
            if d[y]%83!=v:return None
    return d
from collections import defaultdict
def layout(rng,ts):
    d=ordinary_requirements(ts)
    if d is None:return
    opts=R[:];rng.shuffle(opts)
    for a in opts:
        if a<2:continue
        if any(((a+i)%83==0)!=(ts[keys.index(k)]==t) for (k,t),i in d.items()):continue
        h={0}|{(a+i)%83 for i in d.values()}
        if {i for i in h if i-1 in h}!={a}:continue
        cand=[i for i in range(2,83) if i not in h and i-1 not in h and i+1 not in h]
        # Uniformly perturb a maximum independent set by deleting random candidates.
        sets=[[]]
        for i in cand:
            best=sets[-1]
            alt=(sets[-2] if len(sets)>1 and cand[len(sets)-2]==i-1 else best)+[i]
            sets.append(alt if len(alt)>len(best) or len(alt)==len(best) and rng.randrange(2) else best)
        if len(sets[-1])+len(h)>=37:
            return h|set(rng.sample(sets[-1],37-len(h))),a,d
def solve(rows,ts,h,a,d,limit):
    dd=[domains(rows,k,t,h) for k,t in zip(keys,ts)]
    if any(z is None for z in dd):return 0,0,None
    for (k,i),v in d.items():
        j=keys.index(k);t=ts[j]
        z=dd[j][int(i>t),rows[k][i]]
        z&=np.arange(83)==(a+v+i-(t+1 if i>t else 1))%83
    return physical(rows,ts,h,dd,limit)
def main():
    rng=random.Random(2124)
    ts=[21,23,22]
    print(ordinary_requirements(ts),layout(rng,ts),flush=True)
    phys.ties=[]
    root=rng.sample(R,83);p=rng.sample(R,83);h=set(range(0,72,2))|{71}
    while p.index(0) in h:rng.shuffle(p)
    rows={};by=defaultdict(list)
    for k,t in zip(keys,ts):
        z=root;rows[k]=[-1];prev=-1
        for i in range(1,len(data[k])):
            u=0 if i==t else rng.choice(sorted(h-{0}-({70} if prev==71 else set())))
            by[u].append((k,i));prev=u
            rows[k].append(z[u]);z=z[1:]+z[:1] if u else [z[j] for j in p]
    phys.ties=[(x[0],x[1]) for x in by.values() if len(x)>1]
    ctrl=solve(rows,ts,h,71,{},50000)
    print('plant',ctrl[:2],flush=True);assert ctrl[0]!=0
    phys.ties=fixed+implied
    stats=Counter();win=None
    for j in range(3000):
        a0=rng.randrange(21,28);ts=[a0,rng.randrange(21,34),a0+1]
        if len(set(ts))<3:continue
        if any(any(data[k][i]==data[l][i] and i==min(t,u) for i in [min(t,u)]) for (k,t),(l,u) in combinations(zip(keys,ts),2)):continue
        block=layout(rng,ts)
        if not block:stats['nolayout']+=1;continue
        h,a,d=block
        ok,n,key=solve(data,ts,h,a,d,500)
        stats[str(ok)]+=1
        if key:
            win=key|dict(layout=sorted(h),bad=a)
            break
    print(stats,win and (win['times'],win['bad']),flush=True)
    files=[P,source,CORPUS,P.with_name('fork_insert_keys.c'),P.with_name('fork_insert_keys.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(records=stats,win=win,control=ctrl,seed=2124,coordinates='raw zero-based header inclusive. raw1 common reset. E4 W4 E5',hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':
    threading.stack_size(32*1024*1024)
    with ThreadPoolExecutor(1) as pool:pool.submit(main).result()


