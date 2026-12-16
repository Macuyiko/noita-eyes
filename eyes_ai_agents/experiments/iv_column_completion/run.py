import hashlib,importlib.util,itertools,json,time
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=P.parent/'iv_interval_flow'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
spec=importlib.util.spec_from_file_location('n201_small_flow_helpers',OLD/'run.py');flow=importlib.util.module_from_spec(spec);spec.loader.exec_module(flow)
prior=json.loads((OLD/'report.json').read_text());assert sha(OLD/'run.py')==prior['bindings']['experiments/iv_interval_flow/run.py'];assert json.loads((OLD/'audit.json').read_text())['report_sha256']==sha(OLD/'report.json')

def match(rows,p,order):
    m=len(p);T=len(rows);cols=[sum((row>>x&1)<<t for t,row in enumerate(rows)) for x in range(m)];mask=(1<<(T-1))-1;left=[c>>1 for c in cols];right=[c&mask for c in cols]
    for x,y in enumerate(p):
        if y is not None and left[x]!=right[y]:return dict(status='ASSIGNED_EDGE_MISMATCH',tail=x,head=y)
    assigned={y for y in p if y is not None};L=defaultdict(list);R=defaultdict(list);rank={x:i for i,x in enumerate(order)}
    for x in range(m):
        if p[x] is None:L[left[x]].append(x)
        if x not in assigned:R[right[x]].append(x)
    for sig in sorted(L):
        if len(L[sig])>len(R[sig]):return dict(status='FIXED_TABLE_HALL_SHORTAGE',signature=sig,tails=sorted(L[sig],key=rank.get),heads=sorted(R[sig],key=rank.get))
    G=p[:]
    for sig,tails in L.items():
        for x,y in zip(sorted(tails,key=rank.get),sorted(R[sig],key=rank.get)):G[x]=y
    assert sorted(G)==list(range(m));return dict(status='FIXED_TABLE_COMPLETE',G=G)

def disaggregate(p,obs,T,labels,rank,certificate):
    primary,closed,forced=flow.schema(p,obs,T,30);primary.append([T,0,0,30-closed]);assert digest(primary)==certificate['schema_sha256'];remaining={(a,b):f-lo for (a,b,lo,hi),f in zip(primary[:-1],certificate['flows'][:-1])};rows=[0]*T;optional=defaultdict(list)
    for c in flow.geo.components(p,obs,T):
        chain=c['chain'];L=len(chain);D=c['D']
        if c['cycle']:
            D=flow.geo.fold(D,L)
            for t in range(T):
                for i,x in enumerate(chain):
                    if D>>((t+i)%L)&1:rows[t]|=1<<x
            continue
        for s in range(T+L-1):
            cells=[(s-i,x) for i,x in enumerate(chain) if 0<=s-i<T]
            if D>>s&1:
                for t,x in cells:rows[t]|=1<<x
            else:optional[max(0,s-L+1),min(T,s+1)].append((rank[labels[chain[0]]],s,cells))
    for arc,options in optional.items():
        choose=remaining[arc];assert 0<=choose<=len(options)
        for _,_,cells in sorted(options)[:choose]:
            for t,x in cells:rows[t]|=1<<x
        remaining[arc]=0
    assert all(n==0 for n in remaining.values()) and len({r.bit_count() for r in rows})==1 and rows[0].bit_count()<=30
    return rows

def tiny():
    rolling=hashlib.sha256();cases=compatible=assigned_fail=hall=0
    for m in range(1,5):
        full=list(itertools.permutations(range(m)));partial=list(flow.geo.partials(m))
        for T in range(1,4):
            for bits in range(1<<(m*T)):
                rows=[bits>>(m*t)&((1<<m)-1) for t in range(T)];valid=[g for g in full if all((rows[t+1]>>x&1)==(rows[t]>>g[x]&1) for x in range(m) for t in range(T-1))]
                for p in partial:
                    truth=any(all(y is None or g[x]==y for x,y in enumerate(p)) for g in valid);r=match(rows,p,list(range(m)));ok=r['status']=='FIXED_TABLE_COMPLETE';assert ok==truth;cases+=1;compatible+=ok;assigned_fail+=r['status']=='ASSIGNED_EDGE_MISMATCH';hall+=r['status']=='FIXED_TABLE_HALL_SHORTAGE'
                    if ok:assert tuple(r['G']) in valid and all(y is None or r['G'][x]==y for x,y in enumerate(p))
                    elif r['status']=='FIXED_TABLE_HALL_SHORTAGE':assert len(r['tails'])>len(r['heads'])
                    rolling.update(json.dumps([m,T,p,bits,ok],separators=(',',':')).encode()+b'\n')
    return dict(cases=cases,compatible=compatible,assigned_mismatch=assigned_fail,hall_shortage=hall,digest=rolling.hexdigest())

def prefix_and_suffix(rows,u,G,A):
    labels=[x for x in range(83) if x!=u];index={x:i for i,x in enumerate(labels)};C=[u]+labels;R=[index[G[x]] for x in labels];prefix_cells=0;ok=total=0
    for raw in rows:
        ss=flow.geo.helper.tokens(raw,u,83);cut=2*len(raw)//3-1;selected=[]
        for t,x in enumerate(ss):
            for _ in range(t):x=G[x]
            if t<cut:assert x in A;selected.append(index[x]);prefix_cells+=1
            else:total+=1;ok+=x in A
        assert flow.geo.helper.physical(C,R,raw[0],selected)==raw[:cut+1]
    return prefix_cells,[ok,total]

def main():
    assert not (P/'report.json').exists();tt=tiny();bank=json.loads((flow.OLD/'inputs.json').read_text());profiles=[];total=skipped=0
    for d,saved in zip(bank['datasets'],prior['profiles']):
        begun=time.monotonic();labels=[x for x in range(83) if x!=d['head']];idx={x:i for i,x in enumerate(labels)};rank={x:i for i,x in enumerate(d['order'])};order=[idx[x] for x in d['order']];ss=[flow.geo.helper.tokens(row[:2*len(row)//3],d['head'],83) for row in d['rows']];T=max(map(len,ss));obs=[0]*82
        for s in ss:
            for t,x in enumerate(s):obs[idx[x]]|=1<<t
        cases=[];status='FINISHED'
        for j,c in enumerate(saved['cases']):
            if c['result']['status']!='SAT_FINITE_MEMBERSHIP':skipped+=1;continue
            if time.monotonic()-begun>120:status='UNKNOWN_SAFETY';break
            p=[None]*82
            for x in d['order'][:c['depth']]:p[idx[x]]=idx[d['G'][x]]
            if c['edge'] is not None:p[idx[c['edge'][0]]]=idx[c['edge'][1]]
            rows=disaggregate(p,obs,T,labels,rank,c['result']);result=match(rows,p,order);record=dict(prior_case=j,depth=c['depth'],edge=c['edge'],membership_sha256=digest(rows),matching=result)
            if result['status']=='FIXED_TABLE_COMPLETE':
                G=[None]*83
                for i,x in enumerate(labels):G[x]=labels[result['G'][i]]
                A=sorted(labels[x] for x in range(82) if rows[0]>>x&1);count,suffix=prefix_and_suffix(d['rows'],d['head'],G,A);record.update(key_G=G,key_A=A,key_sha256=digest([d['head'],G,A]),prefix_body_replayed=count,suffix=suffix)
            cases.append(record);total+=1
        profiles.append(dict(name=d['name'],status=status,cases=cases,seconds=time.monotonic()-begun));print(d['name'],status,'tables',len(cases),'completed',sum(c['matching']['status']=='FIXED_TABLE_COMPLETE' for c in cases),flush=True)
    out=dict(status='FIXED_MEMBERSHIP_COMPLETION_DIAGNOSTIC_ONLY',tiny=tt,profiles=profiles,processed=total,prior_infeasible_skipped=skipped,actual_jobs='UNRUN',unknown_membership_search='UNRUN',bindings={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in (ROOT/'data/corpus.json',P/'PROTOCOL.md',P/'run.py',OLD/'report.json',OLD/'audit.json',OLD/'run.py',flow.OLD/'inputs.json')});(P/'report.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(tt),flush=True)
if __name__=='__main__':main()
