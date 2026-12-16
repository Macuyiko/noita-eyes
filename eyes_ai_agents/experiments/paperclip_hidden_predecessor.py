"""Previous-output exclusion on the five registered repeat-supported passages."""
import hashlib,json,random
from pathlib import Path
from ortools.sat.python import cp_model
from paperclip_three_distances import WINDOWS,CORPUS,get

def ties(data):
    keep=get(data,'repeat')
    return {k:[((a,s+i),(b,t+i)) for i in range(l) if (data[a][s+i],data[b][t+i]) in keep[k]]
            for k,(a,s,b,t,l) in WINDOWS.items()}

def compare(data,policy,fixed=None,rate=None,cap=20):
    pair=ties(data)
    m=cp_model.CpModel()
    cells=sorted({u for p in pair.values() for edge in p for u in edge})
    labels=sorted({data[k][t-d] for k,t in cells for d in (0,1)})
    rank={x:(fixed[x] if fixed is not None else m.new_int_var(0,82,f'r{x}')) for x in labels}
    if fixed is None:m.add_all_different(list(rank.values()))
    if fixed is None and policy=='free':m.add(rank[labels[0]]==0)
    def mod(v,txt):
        q=m.new_int_var(0,82,txt)
        wind=m.new_int_var(-1,1,'wrap')
        m.add(q==v+83*wind)
        return q
    def before(a,b):
        v=m.new_bool_var('before')
        m.add(a<b).only_enforce_if(v)
        m.add(a>=b).only_enforce_if(~v)
        return v
    phase={}
    def origin(k,t):
        if (k,t) not in phase:
            phase[k,t]=((t-1)*rate)%83 if policy=='clock' else m.new_int_var(0,82,'origin')
        return phase[k,t]
    centers={}
    for k,(a,s,b,t,l) in WINDOWS.items():
        centers[k]=((t-s)*rate)%83 if policy=='clock' else m.new_int_var(0,82,'center')
        if policy=='free':
            for j in range(l):
                wind=m.new_bool_var('wrap')
                m.add(origin(b,t+j)-origin(a,s+j)==centers[k]-83*wind)
    heads={}
    for k,t in cells:
        o=origin(k,t)
        cur=mod(rank[data[k][t]]-o,'visible')
        prev=mod(rank[data[k][t-1]]-o,'hidden')
        heads[k,t]=cur-before(prev,cur)
    for es in pair.values():
        for u,v in es:m.add(heads[u]==heads[v])
    sol=cp_model.CpSolver()
    sol.parameters.max_time_in_seconds=cap
    sol.parameters.num_search_workers=8
    st=sol.solve(m)
    out=dict(status=sol.status_name(st))
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        small={x:sol.value(r) for x,r in rank.items()}
        free=iter(sorted(set(range(83))-set(small.values())))
        ranks=fixed if fixed is not None else [small[x] if x in small else next(free) for x in range(83)]
        circ=sorted(range(83),key=ranks.__getitem__)
        offs={k:sol.value(v) for k,v in centers.items()}
        origins={u:sol.value(v) for u,v in phase.items()}
        def read(k,t):
            at=origins[k,t]
            cards=circ[at:]+circ[:at]
            cards.remove(data[k][t-1])
            return cards.index(data[k][t])
        for k,es in pair.items():
            for u,v in es:
                assert read(*u)==read(*v)
                assert (origins[v]-origins[u])%83==offs[k]
        out.update(ranks=ranks,centers=offs,origins={str(u):v for u,v in origins.items()},rate=rate)
    return out

def passes_geometry(data,rate):
    # For each possible anchor, propagate rank domains on the circle. Disjoint
    # ranks must admit a matching. Failure is necessary, success is inconclusive.
    from collections import defaultdict,deque
    from paperclip_ring_crosscheck import allowed,ALL
    adj=defaultdict(list)
    for k,es in get(data,'repeat').items():
        _,x,_,y,_=WINDOWS[k]
        d=rate*(y-x)
        for a,b in es:
            adj[a].append((b,d));adj[b].append((a,-d))
    for root in adj:
        domains=dict.fromkeys(adj,ALL)
        domains[root]=1
        q=deque([root])
        while q:
            a=q.popleft()
            for b,d in adj[a]:
                new=domains[b]&allowed(domains[a],d)
                if not new:return False
                if new!=domains[b]:
                    domains[b]=new
                    q.append(b)
        owners={}
        def assign(a,seen):
            opts=domains[a]
            while opts:
                bit=opts&-opts
                opts-=bit
                if bit in seen:continue
                seen.add(bit)
                if bit not in owners or assign(owners[bit],seen):
                    owners[bit]=a
                    return True
            return False
        if not all(assign(x,set()) for x in domains):return False
    return True

def replay(data,result):
    order=sorted(range(83),key=result['ranks'].__getitem__)
    by_panel={}
    for k,raw in data.items():
        previous=raw[0]
        origin=0
        inputs=[]
        for c in raw[1:]:
            visible=order[origin:]+order[:origin]
            visible.remove(previous)
            inputs.append(visible.index(c))
            origin=(origin+result['rate'])%83
            previous=c
        # Independently re-encode by stepping through the unpunctured ring.
        previous=raw[0]
        for t,h in enumerate(inputs):
            o=t*result['rate']%83
            hidden=(result['ranks'][previous]-o)%83
            previous=order[(o+h+int(h>=hidden))%83]
            assert previous==raw[t+1]
        by_panel[k]=inputs
    pairs=ties(data)
    for es in pairs.values():
        for (k,t),(j,u) in es:assert by_panel[k][t-1]==by_panel[j][u-1]
    result['input_count']=len({h for seq in by_panel.values() for h in seq})
    result['body_cells']=sum(map(len,by_panel.values()))
    result['matched_occurrences']={k:len(es) for k,es in pairs.items()}
    return by_panel

def main():
    from concurrent.futures import ThreadPoolExecutor
    data=json.loads(CORPUS.read_bytes())['full']
    prev=Path(__file__).with_name('paperclip_three_distances.json')
    old=json.loads(prev.read_bytes())['results']['five_repeat']['ranks']
    results={}
    for name,p,r,rate,cap in [('old_free','free',old,None,8),('new_free','free',None,None,25)]:
        results[name]=compare(data,p,r,rate,cap)
    possible=[s for s in range(83) if passes_geometry(data,s)]
    def test(s):
        r=compare(data,'clock',rate=s,cap=45)
        if 'ranks' in r:replay(data,r)
        print(s,r['status'],r.get('input_count'),flush=True)
        return s,r
    with ThreadPoolExecutor(max_workers=3) as pool:
        results['clock']=dict(pool.map(test,possible))
    # Positive generator: pick a true circle, shift, initial hidden symbol, and
    # body inputs. Verify decoder recovers the exact inputs under that physical key.
    rng=random.Random(2065)
    plant_order=rng.sample(range(83),83)
    for s in range(83):
        seq=rng.choices(range(82),k=140)
        hidden=rng.randrange(83)
        origin=0
        raw=[hidden]
        for h in seq:
            row=plant_order[origin:]+plant_order[:origin]
            row.remove(hidden)
            hidden=row[h]
            raw.append(hidden)
            origin=(origin+s)%83
        for t,h in enumerate(seq):
            o=t*s%83
            hidden_slot=(plant_order.index(raw[t])-o)%83
            now=(plant_order.index(raw[t+1])-o)%83
            assert now-int(hidden_slot<now)==h
    files=(CORPUS,prev,Path(__file__),Path(__file__).with_name('paperclip_three_distances.py'),Path(__file__).with_name('paperclip_ring_crosscheck.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,geometry_survivors=possible,
        scope='Raw1 through panel end, header used as initial hidden card, common origin zero. Per update restore previous and hide current, rotate entire 83-circle including clip. All registered repeated-pair occurrences; constant shift is a special case of free letter shifts. Target exposed.',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}),indent=1))
if __name__=='__main__':main()

