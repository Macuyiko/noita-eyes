import hashlib,importlib.util,json,time
from collections import deque
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=P.parent/'iv_path_geometry'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
spec=importlib.util.spec_from_file_location('n200_geometry',OLD/'run.py');geo=importlib.util.module_from_spec(spec);spec.loader.exec_module(geo)
prior=json.loads((OLD/'report.json').read_text());assert sha(OLD/'run.py')==prior['bindings']['experiments/iv_path_geometry/run.py'];assert json.loads((OLD/'audit.json').read_text())['report_sha256']==sha(OLD/'report.json')

def schema(partial,obs,T,cap):
    cs=geo.components(partial,obs,T);forced=[sum(c['counts'][t] for c in cs) for t in range(T)];closed=0;arcs={}
    for c in cs:
        L=len(c['chain'])
        if c['cycle']:closed+=geo.fold(c['D'],L).bit_count();continue
        for s in range(T+L-1):
            key=(max(0,s-L+1),min(T,s+1));lo,hi=arcs.get(key,(0,0));arcs[key]=(lo+int(c['D']>>s&1),hi+1)
    primary=[[a,b,lo,hi] for (a,b),(lo,hi) in sorted(arcs.items())]
    return primary,closed,forced

def transform(primary,n):
    balance=[0]*n;arcs=[]
    for u,v,lo,hi in primary:assert 0<=lo<=hi;arcs.append([u,v,hi-lo]);balance[u]-=lo;balance[v]+=lo
    demand=sum(b for b in balance if b>0)
    for x,b in enumerate(balance):
        if b>0:arcs.append([n,x,b])
        elif b<0:arcs.append([x,n+1,-b])
    return arcs,demand

def circulation(primary,n):
    arcs,demand=transform(primary,n);N=n+2;S=n;Z=n+1;graph=[[] for _ in range(N)];handles=[]
    for u,v,c in arcs:
        index=len(graph[u]);graph[u].append([v,len(graph[v]),c]);graph[v].append([u,index,0]);handles.append((u,index))
    value=0
    while True:
        level=[-1]*N;level[S]=0;q=deque([S])
        while q:
            u=q.popleft()
            for v,rev,c in graph[u]:
                if c and level[v]<0:level[v]=level[u]+1;q.append(v)
        if level[Z]<0:break
        pos=[0]*N
        def push(u,available):
            if u==Z:return available
            while pos[u]<len(graph[u]):
                edge=graph[u][pos[u]];v,rev,c=edge
                if c and level[v]==level[u]+1:
                    used=push(v,min(available,c))
                    if used:edge[2]-=used;graph[v][rev][2]+=used;return used
                pos[u]+=1
            return 0
        while True:
            used=push(S,10**9)
            if not used:break
            value+=used
    if value==demand:
        flows=[lo+arcs[i][2]-graph[handles[i][0]][handles[i][1]][2] for i,(u,v,lo,hi) in enumerate(primary)]
        return dict(status='SAT_FINITE_MEMBERSHIP',flows=flows,demand=demand)
    reachable={S};q=[S]
    while q:
        for v,rev,c in graph[q.pop()]:
            if c and v not in reachable:reachable.add(v);q.append(v)
    cut=sum(c for u,v,c in arcs if u in reachable and v not in reachable);assert cut==value<demand
    return dict(status='UNSAT_FINITE_MEMBERSHIP_CUT',reachable=sorted(reachable),cut_capacity=cut,demand=demand)

def solve(partial,obs,T,cap):
    primary,closed,forced=schema(partial,obs,T,cap)
    if max(forced)>cap:return dict(status='REJECT_FORCED_ROW',row=forced.index(max(forced)),count=max(forced))
    primary.append([T,0,0,cap-closed]);result=circulation(primary,T+1);result['schema_sha256']=digest(primary);result['closed_forced']=closed
    return result

def oracle_tables(p,m,T,cap):
    good=[False]*(1<<(m*T));rowmask=(1<<m)-1
    for bits in range(1<<(m*T)):
        rows=[bits>>(t*m)&rowmask for t in range(T)];k=rows[0].bit_count()
        if k>cap or any(row.bit_count()!=k for row in rows):continue
        if all(((rows[t+1]>>x)&1)==((rows[t]>>y)&1) for x,y in enumerate(p) if y is not None for t in range(T-1)):good[bits]=True
    for bits in range(len(good)-1,-1,-1):
        if good[bits]:
            rest=bits
            while rest:b=rest&-rest;good[bits^b]=True;rest-=b
    return good

def tiny():
    rolling=hashlib.sha256();cases=strict=0;first=None
    for m in range(1,4):
        for p in geo.partials(m):
            allgood=[oracle_tables(p,m,3,k) for k in range(m+1)]
            for bits in range(1<<(3*m)):
                obs=[sum(((bits>>(t*m+x))&1)<<t for t in range(3)) for x in range(m)];closure=geo.rows(p,obs,3);lower=max(row.bit_count() for row in closure)
                for cap in range(m+1):
                    result=solve(p,obs,3,cap);feasible=result['status']=='SAT_FINITE_MEMBERSHIP';assert feasible==allgood[cap][bits];strong=lower<=cap and not feasible;strict+=strong;cases+=1
                    if strong and first is None:first=[m,p,bits,cap]
                    rolling.update(json.dumps([m,p,bits,cap,feasible],separators=(',',':')).encode()+b'\n')
    toy=[None,None];toy[0]=1
    assert solve(toy,[1,4],3,1)['status']=='UNSAT_FINITE_MEMBERSHIP_CUT' and solve(toy,[1,4],3,2)['status']=='SAT_FINITE_MEMBERSHIP'
    return dict(cases=cases,strict_strengthenings=strict,first_strict=first,digest=rolling.hexdigest())

def main():
    assert not (P/'report.json').exists();tt=tiny();bank=json.loads((OLD/'inputs.json').read_text());records=[];total=0
    for d,profile in zip(bank['datasets'],prior['profiles']):
        begun=time.monotonic();labels=[x for x in range(83) if x!=d['head']];idx={x:i for i,x in enumerate(labels)};ss=[geo.helper.tokens(row[:2*len(row)//3],d['head'],83) for row in d['rows']];T=max(map(len,ss));obs=[0]*82
        for s in ss:
            for t,x in enumerate(s):obs[idx[x]]|=1<<t
        rank={x:i for i,x in enumerate(d['order'])};cases=[];status='FINISHED'
        for pr in profile['depths']:
            depth=pr['depth'];partial=[None]*82
            for x in d['order'][:depth]:partial[idx[x]]=idx[d['G'][x]]
            selected=sorted((c for c in pr['candidates'] if c[2]<=30),key=lambda c:(rank[c[0]],rank[c[1]]))[:32]
            for candidate in [None]+selected:
                if time.monotonic()-begun>120:status='UNKNOWN_SAFETY';break
                p=partial[:]
                if candidate is not None:p[idx[candidate[0]]]=idx[candidate[1]]
                result=solve(p,obs,T,30);cases.append(dict(depth=depth,edge=None if candidate is None else candidate[:2],result=result));total+=1
                if not d['name'].startswith('control') and (candidate is None or d['G'][candidate[0]]==candidate[1]):assert result['status']=='SAT_FINITE_MEMBERSHIP'
            if status!='FINISHED':break
        records.append(dict(name=d['name'],status=status,cases=cases,seconds=time.monotonic()-begun));print(d['name'],status,'cases',len(cases),'flowcuts',sum(c['result']['status']=='UNSAT_FINITE_MEMBERSHIP_CUT' for c in cases),flush=True)
    out=dict(status='FINITE_EQUAL_ROW_FLOW_VALIDATION_PROFILE_ONLY',tiny=tt,profiles=records,cases=total,actual_jobs='UNRUN',unknown_key_search='UNRUN',bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'run.py',OLD/'inputs.json',OLD/'report.json',OLD/'audit.json',OLD/'run.py')});(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(tt),flush=True)
if __name__=='__main__':main()
