"""No solver/fitter imports: finite table oracle, cell-graph schemas, flow/cut checks."""
import hashlib,itertools,json
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=P.parent/'iv_path_geometry'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
read=lambda p:json.loads(p.read_text())

def components(p,obs,T):
    m=len(p);parent=list(range(m*T));size=[1]*(m*T)
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    for x,y in enumerate(p):
        if y is None:continue
        for t in range(T-1):
            a=find((t+1)*m+x);b=find(t*m+y)
            if a!=b:
                if size[a]<size[b]:a,b=b,a
                parent[b]=a;size[a]+=size[b]
    groups=defaultdict(list)
    for cell in range(m*T):groups[find(cell)].append(cell)
    pred={y:x for x,y in enumerate(p) if y is not None};openlabels={x for x,y in enumerate(p) if y is None};todo=list(openlabels)
    while todo:
        x=todo.pop()
        if x in pred and pred[x] not in openlabels:openlabels.add(pred[x]);todo.append(pred[x])
    out=[]
    for cells in groups.values():
        times=[cell//m for cell in cells];assert len(times)==len(set(times));a=min(times);b=max(times)+1;assert sorted(times)==list(range(a,b));forced=any(obs[cell%m]>>(cell//m)&1 for cell in cells);closed=cells[0]%m not in openlabels;assert all((cell%m not in openlabels)==closed for cell in cells)
        out.append(dict(start=a,end=b,forced=forced,closed=closed,cells=cells))
    return out

def graph_schema(p,obs,T,cap):
    cs=components(p,obs,T);arcs=defaultdict(lambda:[0,0]);closed=0;forced=[0]*T
    for c in cs:
        if c['forced']:
            for t in range(c['start'],c['end']):forced[t]+=1
        if c['closed']:
            assert c['start']==0 and c['end']==T
            closed+=c['forced'];continue
        arc=arcs[c['start'],c['end']];arc[0]+=c['forced'];arc[1]+=1
    primary=[[a,b,lo,hi] for (a,b),(lo,hi) in sorted(arcs.items())]
    if max(forced)<=cap:primary.append([T,0,0,cap-closed])
    return primary,closed,forced,cs

def verify(primary,closed,forced,cs,result,T,m,obs,cap):
    if max(forced)>cap:
        assert result==dict(status='REJECT_FORCED_ROW',row=forced.index(max(forced)),count=max(forced));return 'DIRECT'
    assert digest(primary)==result['schema_sha256'] and closed==result['closed_forced'];balance=[0]*(T+1);network=[]
    for u,v,lo,hi in primary:assert 0<=lo<=hi;balance[u]-=lo;balance[v]+=lo;network.append([u,v,hi-lo])
    n=T+1;demand=sum(b for b in balance if b>0)
    for x,b in enumerate(balance):
        if b>0:network.append([n,x,b])
        elif b<0:network.append([x,n+1,-b])
    assert demand==result['demand']
    if result['status']=='SAT_FINITE_MEMBERSHIP':
        flows=result['flows'];assert len(flows)==len(primary);net=[0]*n
        for (u,v,lo,hi),f in zip(primary,flows):assert isinstance(f,int) and lo<=f<=hi;net[u]-=f;net[v]+=f
        assert net==[0]*n
        remaining={(u,v):f-lo for (u,v,lo,hi),f in zip(primary[:-1],flows[:-1])};rows=[0]*T
        for c in cs:
            choose=c['forced']
            if not c['closed'] and not choose and remaining[c['start'],c['end']]>0:remaining[c['start'],c['end']]-=1;choose=True
            if choose:
                for cell in c['cells']:rows[cell//m]|=1<<(cell%m)
        assert all(v==0 for v in remaining.values());assert all((rows[t]>>x&1) for x,mask in enumerate(obs) for t in range(T) if mask>>t&1);assert len({row.bit_count() for row in rows})==1 and rows[0].bit_count()<=cap
        return 'SAT'
    assert result['status']=='UNSAT_FINITE_MEMBERSHIP_CUT';cut=set(result['reachable']);assert len(cut)==len(result['reachable']) and n in cut and n+1 not in cut and all(0<=x<n+2 for x in cut);capacity=sum(c for u,v,c in network if u in cut and v not in cut);assert capacity==result['cut_capacity']<demand
    return 'CUT'

def partials(m):
    possibilities=set()
    for g in itertools.permutations(range(m)):
        for mask in range(1<<m):possibilities.add(tuple(g[x] if mask>>x&1 else -1 for x in range(m)))
    return sorted(possibilities,key=lambda p:(sum(x>=0 for x in p),tuple(i for i,x in enumerate(p) if x>=0),tuple(x for x in p if x>=0)))

def tiny_audit(expected):
    rolling=hashlib.sha256();cases=strict=0;first=None
    for m in range(1,4):
        for pp in partials(m):
            p=[None if y<0 else y for y in pp];tables=[[] for _ in range(m+1)]
            for k in range(m+1):
                rows=[sum(1<<x for x in subset) for subset in itertools.combinations(range(m),k)]
                for table in itertools.product(rows,repeat=3):
                    if all((table[t+1]>>x&1)==(table[t]>>y&1) for x,y in enumerate(p) if y is not None for t in range(2)):tables[k].append(sum(row<<(m*t) for t,row in enumerate(table)))
            allowed=[]
            for cap in range(m+1):
                valid=set()
                for mask in itertools.chain.from_iterable(tables[:cap+1]):
                    subset=mask
                    while True:
                        valid.add(subset)
                        if subset==0:break
                        subset=(subset-1)&mask
                allowed.append(valid)
            for bits in range(1<<(3*m)):
                obs=[sum((bits>>(t*m+x)&1)<<t for t in range(3)) for x in range(m)];cs=components(p,obs,3);forced=[sum(c['forced'] for c in cs if c['start']<=t<c['end']) for t in range(3)]
                for cap in range(m+1):
                    feasible=bits in allowed[cap];strong=max(forced)<=cap and not feasible;strict+=strong;cases+=1
                    if strong and first is None:first=[m,p,bits,cap]
                    rolling.update(json.dumps([m,p,bits,cap,feasible],separators=(',',':')).encode()+b'\n')
    assert dict(cases=cases,strict_strengthenings=strict,first_strict=first,digest=rolling.hexdigest())==expected

def normalize(row,u):
    token=[None if x==u else x for x in range(83)];current=u;out=[]
    for i,c in enumerate(row):
        if i:assert c!=current and token[c] is not None;out.append(token[c])
        token[current],token[c]=token[c],None;current=c
    return out

def main():
    r=read(P/'report.json')
    for name,h in r['bindings'].items():assert sha(ROOT/name)==h
    prior=read(OLD/'report.json');old_audit=read(OLD/'audit.json');assert old_audit['status']=='PASS_EXACT_PARTIAL_CLOSURE_PROFILE_AUDIT' and old_audit['report_sha256']==sha(OLD/'report.json')
    for name,h in prior['bindings'].items():assert sha(ROOT/name)==h
    bank=read(OLD/'inputs.json');tiny_audit(r['tiny']);counts=defaultdict(int);summaries=[];negative_sat=negative_cut=None;invariance=[]
    for d,old_profile,saved in zip(bank['datasets'],prior['profiles'],r['profiles']):
        assert saved['name']==d['name'] and saved['status']=='FINISHED';labels=[x for x in range(83) if x!=d['head']];idx={x:i for i,x in enumerate(labels)};rank={x:i for i,x in enumerate(d['order'])};ss=[normalize(row[:2*len(row)//3],d['head']) for row in d['rows']];T=max(map(len,ss));obs=[0]*82
        for s in ss:
            for t,x in enumerate(s):obs[idx[x]]|=1<<t
        expected=[]
        for old in old_profile['depths']:
            chosen=sorted((c for c in old['candidates'] if c[2]<=30),key=lambda c:(rank[c[0]],rank[c[1]]))[:32];expected.extend((old['depth'],None if c is None else c[:2]) for c in [None]+chosen)
        assert [(c['depth'],c['edge']) for c in saved['cases']]==expected;cuts=[];outcomes=[]
        for case in saved['cases']:
            depth=case['depth'];p=[None]*82
            for x in d['order'][:depth]:p[idx[x]]=idx[d['G'][x]]
            if case['edge'] is not None:p[idx[case['edge'][0]]]=idx[case['edge'][1]]
            primary,closed,forced,cs=graph_schema(p,obs,T,30);result=case['result'];outcome=verify(primary,closed,forced,cs,result,T,82,obs,30);counts[outcome]+=1;outcomes.append((depth,None if case['edge'] is None else [rank[x] for x in case['edge']],outcome))
            if outcome=='CUT':cuts.append(dict(depth=depth,edge=case['edge'],base=case['edge'] is None))
            if not d['name'].startswith('control') and (case['edge'] is None or d['G'][case['edge'][0]]==case['edge'][1]):assert outcome=='SAT'
            if outcome=='SAT' and negative_sat is None:negative_sat=(primary,closed,forced,cs,result,T,82,obs,30)
            if outcome=='CUT' and negative_cut is None:negative_cut=(primary,closed,forced,cs,result,T,82,obs,30)
        summaries.append(dict(name=d['name'],cases=len(saved['cases']),new_cuts=cuts));invariance.append(outcomes)
    for i in range(4):assert invariance[3*i]==invariance[3*i+1]
    assert sum(counts.values())==r['cases'] and r['actual_jobs']==r['unknown_key_search']=='UNRUN'
    for fixture,field in [(negative_sat,'flows'),(negative_cut,'cut_capacity')]:
        assert fixture is not None;args=list(fixture);bad=dict(args[4])
        if field=='flows':bad['flows']=bad['flows'][:];bad['flows'][-1]=args[0][-1][3]+1
        else:bad['cut_capacity']+=1
        args[4]=bad
        try:verify(*args)
        except AssertionError:pass
        else:raise AssertionError('damaged certificate admitted')
    out=dict(status='PASS_EQUAL_ROW_INTERVAL_FLOW_AUDIT',tiny_cases=r['tiny']['cases'],tiny_strict_strengthenings=r['tiny']['strict_strengthenings'],profile_certificates=dict(counts),negative_certificate_checks=2,source_bank='Reused N200 fully hash-validated prerequisite, not fresh source recovery',summary=summaries,report_sha256=sha(P/'report.json'),checker_sha256=sha(Path(__file__)),scope='Exact finite membership/equal-row feasibility; necessary partial-key relaxation only, no full G completion or actual fit.')
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
