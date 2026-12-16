import collections,hashlib,itertools,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
PERMS=list(itertools.permutations(range(3)));INV=[tuple(p.index(i)for i in range(3))for p in PERMS]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def transport(rows,external,trim):
    paths={}
    for n,row in rows.items():
        loc=list(range(1,84));blank=0;path=[None]*len(row)
        for t,c in enumerate(row):
            if external and t==0:continue
            target=loc[c];path[t]=(blank,target);loc[c],blank=blank,target
        paths[n]=path
    windows=[('E2',40,71,'E2',75),('E4',69,102,'W4',72),('W1',29+trim,57,'E2',34+trim),('E1',34,50,'W1',34)]
    maps=[]
    for a,s,e,b,t in windows:
        m={}
        for k in range(e-s):
            for x,y in zip(paths[a][s+k],paths[b][t+k]):assert m.get(x,y)==y;m[x]=y
        assert len(set(m.values()))==len(m);maps.append(m)
    return maps
def components(maps):
    adj=[[]for _ in range(84)]
    for j,m in enumerate(maps):
        for x,y in m.items():adj[x].append((y,j,0));adj[y].append((x,j,1))
    unseen=set(range(84));out=[]
    while unseen:
        root=min(unseen);seen={root};todo=[root]
        for x in todo:
            for y,j,inverse in adj[x]:
                if y not in seen:seen.add(y);todo.append(y)
        unseen-=seen;out.append(sorted(seen))
    return adj,out
def options(adj,nodes,actions):
    out=[]
    for rootcol in ([0]if 0 in nodes else range(3)):
        q={nodes[0]:rootcol};todo=[nodes[0]];bad=False
        for x in todo:
            for y,j,inverse in adj[x]:
                p=INV[actions[j]]if inverse else PERMS[actions[j]];c=p[q[x]]
                if y in q:
                    if q[y]!=c:bad=True;break
                else:q[y]=c;todo.append(y)
            if bad:break
        if not bad:
            count=tuple(sum(v==i for v in q.values())for i in range(3))
            if max(count)<=28:out.append((count,q))
    return out
def test(adj,comps,actions):
    opts=[options(adj,c,actions)for c in comps]
    if any(not o for o in opts):return None,'component'
    states={(0,0,0):[]}
    for choices in opts:
        nxt={}
        for total,path in states.items():
            for j,(counts,q)in enumerate(choices):
                target=tuple(a+b for a,b in zip(total,counts))
                if max(target)<=28 and target not in nxt:nxt[target]=path+[j]
        states=nxt
        if not states:return None,'capacity'
    if (28,28,28)not in states:return None,'capacity'
    q={}
    for choices,j in zip(opts,states[(28,28,28)]):q.update(choices[j][1])
    return [q[i]for i in range(84)],None
def fit(maps):
    begin=time.monotonic();adj,comps=components(maps);reasons=[]
    for action in itertools.product(range(6),repeat=4):
        if time.monotonic()-begin>=120:return dict(status='UNKNOWN',reasons=reasons,seconds=time.monotonic()-begin)
        chart,reason=test(adj,comps,action);reasons.append(reason)
        if chart is not None:
            key=dict(actions=list(action),chart=chart);return dict(status='SAT',key=key,key_sha256=digest(key),reasons=reasons,components=list(map(len,comps)),seconds=time.monotonic()-begin)
    return dict(status='EXHAUSTED',reasons=reasons,components=list(map(len,comps)),seconds=time.monotonic()-begin)
def fixture(seed,sizes):
    rng=random.Random(seed);pairs=list(itertools.combinations(range(8),2));slots=[(p,c)for p in pairs for c in range(3)];index={s:i for i,s in enumerate(slots)}
    chart=rng.sample(range(84),84);inverse={s:i for i,s in enumerate(chart)};actions=[];maps=[]
    for j,size in enumerate(sizes):
        p=rng.sample(range(8),8)if j<3 else[1,2,3,0,4,5,6,7]
        dial=rng.sample(range(3),3)if j<3 else[0,1,2]
        image=[index[(tuple(sorted(p[x]for x in pair)),dial[c])]for pair,c in slots];actions.append(dict(cards=p,dial=dial))
        if j<3:domain=rng.sample(range(84),size)
        else:
            unseen=set(range(84));cycles=[]
            while unseen:
                start=min(unseen);cyc=[];x=start
                while x not in cyc:cyc.append(x);unseen.remove(x);x=image[x]
                cycles.append(cyc)
            fixed=[c[0]for c in cycles if len(c)==1];moving=[c for c in cycles if len(c)>=3 and chart[0]not in c]
            rng.shuffle(moving);domain=[inverse[s]for s in rng.sample(fixed,10)]
            # N796 transport stutter has10fixed edges plus paths3/2/2.
            for cyc,n in zip(moving,[2,1,1]):domain.extend(inverse[s]for s in cyc[:n])
            assert len(domain)==size
        maps.append({x:inverse[image[chart[x]]]for x in domain})
    return dict(seed=seed,chart=chart,actions=actions,maps=maps,key_sha256=digest(dict(chart=chart,actions=actions)))
def main():
    begin=time.monotonic();corpus=ROOT/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    cases={f'raw{int(external)}_h5trim{trim}':transport(rows,external,trim)for external in [False,True]for trim in [0,1]}
    sizes=list(map(len,next(iter(cases.values()))));assert sizes[-1]==14
    sources=[fixture(814000+i,sizes)for i in range(2)];sourcefits=[]
    for src in sources:
        f=fit(src['maps']);assert f['status']=='SAT';sourcefits.append(f);print('SOURCE',src['seed'],f['status'],len(f['reasons']),flush=True)
    inp=dict(cases=cases,sources=sources);(HERE/'inputs.json').write_text(json.dumps(inp,indent=2)+'\n');actual={}
    for name,maps in cases.items():
        actual[name]=fit(maps);f=actual[name];print(name,f['status'],len(f['reasons']),'seconds',round(f['seconds'],3),flush=True)
    rec=dict(sources=sourcefits,actual=actual,seconds=time.monotonic()-begin,hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in [corpus,HERE/'PLAN.md',HERE/'run.py',HERE/'inputs.json']})
    (HERE/'result.json').write_text(json.dumps(rec,indent=2)+'\n');print('DONE',round(rec['seconds'],3),flush=True)
if __name__=='__main__':main()
