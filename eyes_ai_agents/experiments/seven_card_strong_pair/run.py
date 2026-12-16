import collections,hashlib,itertools,json,math,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def canon(t):return min(t,t[1:]+t[:1],t[2:]+t[:2])
def ctype(p):
    seen=set();lengths=[]
    for i in range(7):
        if i in seen:continue
        n=0
        while i not in seen:seen.add(i);i=p[i];n+=1
        lengths.append(n)
    return tuple(sorted(lengths))
PERMS=list(itertools.permutations(range(7)));PINDEX={p:i for i,p in enumerate(PERMS)}
SLOTS=[t for a,b,c in itertools.combinations(range(7),3)for t in [(a,b,c),(a,c,b)]];INDEX={s:i for i,s in enumerate(SLOTS)}
ACTIONS=[[INDEX[canon(tuple(p[x]for x in (s if flip==0 else(s[0],s[2],s[1]))))]for s in SLOTS]for p in PERMS for flip in [0,1]]
ORDERS=[math.lcm(*ctype(p),2 if flip else 1)for p in PERMS for flip in [0,1]]
REP={}
for i,p in enumerate(PERMS):
    for flip in [0,1]:REP.setdefault((ctype(p),flip),2*i+flip)
AREPS=sorted(a for a in REP.values()if ORDERS[a]>=7);BS=[b for b,o in enumerate(ORDERS)if o>=4]
def maps(rows):
    out=[]
    for a,s,e,b,t in [('E4',68,102,'W4',71),('W1',29,57,'E2',34)]:
        m={}
        for x,y in zip(rows[a][s:e],rows[b][t:t+e-s]):assert m.get(x,y)==y;m[x]=y
        assert len(set(m.values()))==len(m);out.append(m)
    return out
def component(ms):
    adj=collections.defaultdict(set)
    for m in ms:
        for x,y in m.items():adj[x].add(y);adj[y].add(x)
    seen={77};todo=[77]
    for x in todo:
        for y in sorted(adj[x]-seen):seen.add(y);todo.append(y)
    return sorted(seen)
def fit(ms,nodes,deadline):
    ops=[]
    for m in ms:ops.extend([m,{y:x for x,y in m.items()}])
    hits=[];counts=[];complete=True
    for a in AREPS:
        if time.monotonic()>deadline:complete=False;break
        aa=ACTIONS[a];ainv=[aa.index(i)for i in range(70)];pairs=0;roots=0
        for b in BS:
            bb=ACTIONS[b];fixed=[r for r in range(70)if bb[aa[r]]==r]
            if not fixed or len(fixed)==70:continue
            pairs+=1;roots+=len(fixed);perms=[aa,ainv,bb,[bb.index(i)for i in range(70)]]
            for root in fixed:
                q={77:root};used={root:77};todo=[77];failed=False
                for x in todo:
                    for op,m in enumerate(ops):
                        if x not in m:continue
                        y=m[x];z=perms[op][q[x]]
                        if y in q:
                            if q[y]!=z:failed=True;break
                        elif z in used:failed=True;break
                        else:q[y]=z;used[z]=y;todo.append(y)
                    if failed:break
                if not failed:assert set(q)==set(nodes);hits.append(dict(A=a,B=b,root=root,chart=q))
        counts.append(dict(A=a,pairs=pairs,roots=roots))
    return dict(complete=complete,counts=counts,hits=hits)
def source(seed,mode):
    rng=random.Random(seed);chart=dict(zip([77]+[x for x in range(83)if x!=77][:69],rng.sample(range(70),70)))
    root=INDEX[(0,1,2)];other=next(k for k,v in chart.items()if v==root);chart[77],chart[other]=chart[other],chart[77]
    a=2*PINDEX[(1,2,3,4,5,6,0)]+mode
    fp=(1,2,0,4,3,5,6)if mode==0 else(1,0,2,3,4,5,6)
    f=2*PINDEX[fp]+mode;aa=ACTIONS[a];ff=ACTIONS[f];ainv=[aa.index(i)for i in range(70)]
    bb=[ff[ainv[i]]for i in range(70)];b=ACTIONS.index(bb);assert ORDERS[b]>=4
    # Hidden card renaming (leaves central flip unchanged).
    r=rng.sample(range(7),7);rinv=[r.index(i)for i in range(7)]
    gens=[]
    for g in [a,b]:
        p=PERMS[g//2];q=tuple(r[p[rinv[i]]]for i in range(7));gens.append(2*PINDEX[q]+g%2)
    # Conjugate chart too so the fixed-root condition is preserved.
    rel=ACTIONS[2*PINDEX[tuple(r)]];chart={k:rel[v]for k,v in chart.items()};inv={v:k for k,v in chart.items()}
    ms=[{x:inv[ACTIONS[g][v]]for x,v in chart.items()}for g in gens]
    assert ms[1][ms[0][77]]==77 and len(component(ms))==70
    key=dict(chart=chart,generators=gens);return dict(seed=seed,mode=mode,maps=ms,**key,key_sha256=digest(key))
def main():
    begin=time.monotonic();rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    ms=maps(rows);nodes=component(ms);assert len(nodes)==23
    sources=[source(811000+i,i)for i in range(2)];sourcefits=[]
    for src in sources:
        f=fit(src['maps'],component(src['maps']),time.monotonic()+120);assert f['complete']and f['hits'];sourcefits.append(f)
        print('SOURCE',src['seed'],'hits',len(f['hits']),flush=True)
    actual=fit(ms,nodes,time.monotonic()+120)
    inp=dict(maps=ms,nodes=nodes,sources=sources,slots=SLOTS,Areps=AREPS,actions_sha256=digest(ACTIONS))
    (HERE/'inputs.json').write_text(json.dumps(inp,indent=2)+'\n')
    result=dict(sources=sourcefits,actual=actual,seconds=time.monotonic()-begin,
        hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p)for p in [ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'inputs.json']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(complete=actual['complete'],Areps=len(AREPS),pairs=sum(c['pairs']for c in actual['counts']),roots=sum(c['roots']for c in actual['counts']),hits=len(actual['hits']),seconds=result['seconds']),indent=2))
if __name__=='__main__':main()
