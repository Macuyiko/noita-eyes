"""Two independent entry decks, one set of read positions across four copies."""
from pathlib import Path
import hashlib,json,random
import numpy as np
from numba import njit
import seeded_passage_free_completion as base

def core_info(body):
    first=list(body[:25])
    order=list(dict.fromkeys(first))
    ks=[order.index(v) for v in first]
    prev={x:i for x,i in zip(first,ks)}
    last={x:i for x,i in zip(body[-25:],ks)}
    assert len(last)==len(order) and all(last[x]==i for x,i in zip(body[-25:],ks))
    edges=[(prev[x],last[x]) for x in sorted(prev.keys()&last.keys())]
    bridge=[(prev.get(x,-1),last.get(x,-1)) for x in body[25:-25]]
    return ks,edges,np.array(bridge)

def graph(n,edges):
    adj=[[] for _ in range(n)]
    for a,b,k in edges:
        adj[a].append((b,k))
        adj[b].append((a,k^1))
    seen=set()
    out=[]
    for start in range(n):
        if start in seen:continue
        queue=[start]
        seen.add(start)
        path=[(-1,start,0)]
        for a in queue:
            for b,k in adj[a]:
                if b not in seen:
                    seen.add(b)
                    queue.append(b)
                    path.append((a,b,k))
        for a,b,k in edges:
            if a in queue:path.append((a,b,k))
        out.append(np.asarray(path,dtype=np.int64))
    return sorted(out,key=lambda a:-len(a))

@njit
def components_ok(glist,maps,dom):
    for edges in glist:
        start=edges[0,1]
        ok=False
        for x in range(83):
            if not dom[start,x]:continue
            val=np.full(dom.shape[0],-1)
            val[start]=x
            hit=True
            for i in range(1,len(edges)):
                a,b,k=edges[i]
                v=maps[k,val[a]]
                if (val[b]!=-1 and val[b]!=v) or not dom[b,v]:
                    hit=False
                    break
                val[b]=v
            if hit:
                ok=True
                break
        if not ok:return False
    return True

@njit
def local(rows,cls,after,init,bridge,glist):
    codes=[]
    tables=[]
    domains=[]
    for code in range(3**len(bridge)):
        tmp=code
        q=after.copy()
        dom=init.copy()
        visits=np.empty((len(bridge),83),np.int8)
        for t in range(len(bridge)):
            j=tmp%3
            tmp//=3
            for x in range(83):
                visits[t,x]=cls[q[x]]==j
                q[x]=rows[j,q[x]]
        inv=np.argsort(q)
        for t in range(len(bridge)):
            a,b=bridge[t]
            for x in range(83):
                if a>=0 and not visits[t,x]:dom[a,x]=False
                if b>=0 and not visits[t,inv[x]]:dom[b,x]=False
        maps=np.stack((q,inv))
        if components_ok(glist,maps,dom):
            codes.append(code)
            tables.append(maps)
            domains.append(dom)
    return codes,tables,domains

@njit
def combine(wtab,wdom,etab,edom,graph):
    result=[]
    for w in range(len(wtab)):
        for e in range(len(etab)):
            m=np.concatenate((wtab[w],etab[e]))
            if components_ok(graph,m,wdom[w]&edom[e]):result.append((w,e))
    return result

def check(bodies,schedule,rows,cls):
    wk,we,wb=core_info(bodies[0])
    ek,ee,eb=core_info(bodies[1])
    assert wk==ek
    n=max(wk)+1
    dom=np.ones((n,83),dtype=np.bool_)
    q=np.arange(83)
    for k,j in zip(wk,schedule):
        dom[k] &= cls[q]==j
        q=rows[j,q]
    def prep(edges,bridge):
        return local(rows,cls,q,dom,bridge,graph(n,[(a,b,0) for a,b in edges]))
    w,wt,wd=prep(we,wb)
    e,et,ed=prep(ee,eb)
    allg=graph(n,[(a,b,0) for a,b in we]+[(a,b,2) for a,b in ee])
    hits=combine(np.asarray(wt),np.asarray(wd),np.asarray(et),np.asarray(ed),allg) if w and e else []
    return dict(local=[len(w),len(e)],pairs=[[int(w[i]),int(e[j])] for i,j in hits])

def recover(bodies,schedule,rows,cls,pairs):
    ks,_,_=core_info(bodies[0])
    n=max(ks)+1
    legal=[set(range(83)) for _ in range(n)]
    after=list(range(83))
    for k,j in zip(ks,schedule):
        legal[k]&={x for x in range(83) if cls[after[x]]==j}
        after=[rows[j][v] for v in after]
    for pair in pairs:
        edges=[]
        actions=[]
        gaps=[]
        for idx,(code,body) in enumerate(zip(pair,bodies)):
            _,local_edges,_=core_info(body)
            edges.extend((a,b,2*idx) for a,b in local_edges)
            q=after[:]
            gd={}
            for c in body[25:-25]:
                j=code%3
                code//=3
                gd.setdefault(c,set(range(83))).intersection_update(x for x in range(83) if cls[q[x]]==j)
                q=[rows[j][v] for v in q]
            actions.extend([q,sorted(range(83),key=q.__getitem__)])
            gaps.append(gd)
        groups=[]
        for path in graph(n,edges):
            opts=[]
            for x in legal[path[0,1]]:
                vs={path[0,1]:x}
                for a,b,k in path[1:]:
                    v=actions[k][vs[a]]
                    if v not in legal[b] or (b in vs and vs[b]!=v):break
                    vs[b]=v
                else:
                    assignments=[{},{}]
                    good=True
                    for panel,body in enumerate(bodies):
                        m=assignments[panel]
                        for t,k in enumerate(ks):
                            if k not in vs:continue
                            for c,slot in ((body[t],vs[k]),(body[-25+t],actions[2*panel+1][vs[k]])):
                                if (c in m and m[c]!=slot) or (c in gaps[panel] and slot not in gaps[panel][c]):good=False
                                m[c]=slot
                        if len(m)!=len(set(m.values())):good=False
                    if good:opts.append(assignments)
            groups.append(opts)
        for panel,body in enumerate(bodies):
            for c,slots in gaps[panel].items():
                if c not in body[:25]+body[-25:]:
                    opts=[]
                    for slot in slots:
                        m=[{},{}];m[panel][c]=slot;opts.append(m)
                    groups.append(opts)
        choices=[[(sum(1<<v for v in a.values()),sum(1<<v for v in b.values()),a,b) for a,b in opts] for opts in groups]
        nodes=0
        def pack(groups):
            nonlocal nodes
            nodes+=1
            if nodes>5000 or any(not g for g in groups):return None
            if not groups:return []
            i=min(range(len(groups)),key=lambda i:len(groups[i]))
            for option in groups[i]:
                left,right,*_=option
                rest=[[v for v in g if not ((left&v[0]) or (right&v[1]))] for j,g in enumerate(groups) if j!=i]
                r=pack(rest)
                if r is not None:return [option]+r
                if nodes>5000:break
        sol=pack(choices)
        if sol is None:continue
        roots=[];prior=None
        for panel,body in enumerate(bodies):
            m={c:v for option in sol for c,v in option[2+panel].items()}
            unused=iter(sorted(set(range(83))-set(m.values())))
            root=[m[c] if c in m else next(unused) for c in range(83)]
            hs=base.replay(body,root,rows,cls)
            assert base.encrypt(hs,root,rows,cls)==body and hs[:25]==hs[-25:]
            assert [cls[h] for h in hs[:25]]==schedule
            if prior is not None:assert prior==hs[:25]
            roots.append(root);prior=hs[:25]
        return dict(pair=pair,roots=roots,heads=prior,tried=pairs.index(pair)+1)

def fork_check(data,bodies,roots,rows,cls):
    assert data['W1'][1:25]==data['E2'][1:25]
    inv=[sorted(range(83),key=r.__getitem__) for r in rows]
    sides=[]
    stats=[]
    for k,end,body,root in zip(('W1','E2'),(32,37),bodies,roots):
        pinned=set(body)
        chart=dict((c,root[c]) for c in pinned)
        depths=[1]
        states=[(list(range(83)),{})]
        free=set(range(83))-set(chart.values())
        for t in reversed(range(25,end)):
            c=data[k][t]
            nxt=[]
            for q,dom in states:
                for j,iv in enumerate(inv):
                    prev=[iv[v] for v in q]
                    if c in chart:
                        if cls[prev[chart[c]]]==j:nxt.append((prev,dom))
                    else:
                        keep={x for x in dom.get(c,free) if cls[prev[x]]==j}
                        if keep:nxt.append((prev,dom|{c:keep}))
            states=nxt
            depths.append(len(states))
        stats.append(depths)
        sides.append([{c:q[x] for c,x in chart.items()} for q,_ in states])
    shared=sorted(set(bodies[0])&set(bodies[1]))
    a,b=[{tuple(m[c] for c in shared) for m in ss} for ss in sides]
    return dict(boundary=25,rewind_path_counts=stats,shared_pinned=len(shared),matching_signatures=len(a&b),
                scope='Necessary only: all unnamed cards left free; backwards domain pruning ignores collisions among unnamed cards.')
def main():
    data=json.loads(base.SRC.read_bytes())['full']
    alt=base.HERE/'seeded_passage_alternate_schedule.json'
    new=json.loads(alt.read_bytes())['trials'][-1]['witness']['deck']
    original=json.loads(base.H5.read_bytes())['results']['27']['full']
    key=json.loads(base.SYNC.read_bytes())['witness']
    gen=base.rng(int(key['seed']))
    rows=[base.shuffled(83,gen) for _ in range(3)]
    cls=key['classes']
    target=[data['W1'][32:87],data['E2'][37:97]]
    out={}
    for name,deck in [('original',original),('alternate',new)]:
        root=sorted(range(83),key=deck.__getitem__)
        heads=base.replay(data['W1'][1:57],root,rows,cls)[31:56]
        schedule=[cls[h] for h in heads]
        pr=random.Random(2055)
        synth=[];codes=[]
        for l in (5,10):
            entry=pr.sample(range(83),83)
            middle=pr.choices([h for h in range(83) if cls[h]>=0],k=l)
            synth.append(base.encrypt(heads+middle+heads,entry,rows,cls))
            codes.append(sum(cls[h]*3**i for i,h in enumerate(middle)))
        for kind,b in [('plant',synth),('target',target)]:
            r=check(b,schedule,np.array(rows),np.array(cls))
            if kind=='plant':assert codes in r['pairs']
            r['witness']=recover(b,schedule,rows,cls,r['pairs'])
            if kind=='target' and r['witness']:
                r['fork']=fork_check(data,b,r['witness']['roots'],rows,cls)
                print(r['fork'],flush=True)
            print('physical',r['witness']['tried'] if r['witness'] else None,flush=True)
            print(name,kind,r['local'],len(r['pairs']),flush=True)
            out[name+'_'+kind]=r
    files=[base.SRC,base.SYNC,base.H5,alt,Path(__file__),Path(base.__file__),base.HERE/'pair_seed_calendar.py']
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=out,scope='Raw W1[32:87),E2[37:97), independent local entry charts. Same 25 heads and fixed classes, necessary per-component root constraints including bridge labels shared with either core. All exposed.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()


