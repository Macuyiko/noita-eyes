"""Independent cell-graph disaggregation, direct matching/Hall and physical replay."""
import hashlib,importlib.util,itertools,json
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];OLD=P.parent/'iv_interval_flow'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
read=lambda p:json.loads(p.read_text())
spec=importlib.util.spec_from_file_location('independent_n201_cell_graph',OLD/'check.py');cell=importlib.util.module_from_spec(spec);spec.loader.exec_module(cell)
assert sha(OLD/'check.py')==read(OLD/'audit.json')['checker_sha256']

def partials(m):
    unique=set()
    for g in itertools.permutations(range(m)):
        for mask in range(1<<m):unique.add(tuple(g[x] if mask>>x&1 else -1 for x in range(m)))
    return [[None if y<0 else y for y in p] for p in sorted(unique,key=lambda p:(sum(x>=0 for x in p),tuple(i for i,x in enumerate(p) if x>=0),tuple(x for x in p if x>=0)))]

def tiny_audit(expected):
    rolling=hashlib.sha256();cases=compatible=badassigned=hall=0
    for m in range(1,5):
        allg=list(itertools.permutations(range(m)));ps=partials(m)
        for T in range(1,4):
            for bits in range(1<<(m*T)):
                M=[[bits>>(t*m+x)&1 for x in range(m)] for t in range(T)];valid=[g for g in allg if all(M[t+1][x]==M[t][g[x]] for t in range(T-1) for x in range(m))]
                for p in ps:
                    ok=any(all(y is None or y==g[x] for x,y in enumerate(p)) for g in valid);assigned=any(M[t+1][x]!=M[t][y] for x,y in enumerate(p) if y is not None for t in range(T-1));cases+=1;compatible+=ok;badassigned+=assigned;hall+=not ok and not assigned
                    rolling.update(json.dumps([m,T,p,bits,ok],separators=(',',':')).encode()+b'\n')
    assert dict(cases=cases,compatible=compatible,assigned_mismatch=badassigned,hall_shortage=hall,digest=rolling.hexdigest())==expected

def reconstruct(p,obs,T,labels,rank,cert):
    primary,closed,forced,cs=cell.graph_schema(p,obs,T,30);assert digest(primary)==cert['schema_sha256'];flows=cert['flows'];assert len(primary)==len(flows);balance=[0]*(T+1)
    for (a,b,lo,hi),f in zip(primary,flows):assert lo<=f<=hi;balance[a]-=f;balance[b]+=f
    assert not any(balance);need={(a,b):f-lo for (a,b,lo,hi),f in zip(primary[:-1],flows[:-1])};pred={y:x for x,y in enumerate(p) if y is not None};head={};distance={}
    for h in range(82):
        if h in pred:continue
        x=h;i=0
        while x is not None:head[x]=h;distance[x]=i;i+=1;x=p[x]
    rows=[0]*T;optional=defaultdict(list)
    for c in cs:
        if c['forced']:
            for v in c['cells']:rows[v//82]|=1<<(v%82)
        elif not c['closed']:
            v=c['cells'][0];t,x=divmod(v,82);h=head[x];s=t+distance[x];assert all(vv//82+distance[vv%82]==s and head[vv%82]==h for vv in c['cells']);optional[c['start'],c['end']].append((rank[labels[h]],s,c['cells']))
    for interval,choices in optional.items():
        take=need[interval];assert 0<=take<=len(choices)
        for _,_,cells in sorted(choices)[:take]:
            for v in cells:rows[v//82]|=1<<(v%82)
        need[interval]=0
    assert not any(need.values());assert len({row.bit_count() for row in rows})==1 and rows[0].bit_count()<=30
    assert all(rows[t]>>x&1 for x,mask in enumerate(obs) for t in range(T) if mask>>t&1)
    return rows

def validate_matching(rows,p,order,result):
    T=len(rows);m=len(p);rank={x:i for i,x in enumerate(order)};left={x:tuple(rows[t+1]>>x&1 for t in range(T-1)) for x in range(m)};right={y:tuple(rows[t]>>y&1 for t in range(T-1)) for y in range(m)}
    assert all(y is None or left[x]==right[y] for x,y in enumerate(p));heads=set(range(m))-{y for y in p if y is not None};tails={x for x,y in enumerate(p) if y is None}
    if result['status']=='FIXED_TABLE_COMPLETE':
        G=result['G'];assert sorted(G)==list(range(m)) and all(y is None or G[x]==y for x,y in enumerate(p));assert all(left[x]==right[G[x]] for x in range(m))
        for sig in set(left[x] for x in tails):
            xs=sorted((x for x in tails if left[x]==sig),key=rank.get);ys=sorted((y for y in heads if right[y]==sig),key=rank.get);assert len(xs)==len(ys) and [G[x] for x in xs]==ys
        return 'COMPLETE'
    assert result['status']=='FIXED_TABLE_HALL_SHORTAGE';sig=result['signature'];word=tuple(sig>>t&1 for t in range(T-1));xs=sorted((x for x in tails if left[x]==word),key=rank.get);ys=sorted((y for y in heads if right[y]==word),key=rank.get);assert result['tails']==xs and result['heads']==ys and len(xs)>len(ys)
    # Direct neighbor enumeration: this is the ENTIRE neighborhood of the witness.
    assert {y for x in xs for y in heads if all(rows[t+1]>>x&1==rows[t]>>y&1 for t in range(T-1))}==set(ys)
    return 'HALL'

def physical_replay(raws,u,G,A):
    labels=[x for x in range(83) if x!=u];C=[u]+labels;index={x:i for i,x in enumerate(labels)};R=[index[G[x]] for x in labels];S={index[x]+1 for x in A};prefix=ok=total=0
    for raw in raws:
        position={x:i for i,x in enumerate(C)}
        def swap(c):
            top=next(x for x,v in position.items() if v==0);position[top],position[c]=position[c],0
        swap(raw[0]);cut=2*len(raw)//3
        for j,c in enumerate(raw[1:],1):
            selected=position[c];assert selected>0
            if j<cut:assert selected in S;prefix+=1
            else:total+=1;ok+=selected in S
            swap(c);position={x:(0 if q==0 else R[q-1]+1) for x,q in position.items()}
    return prefix,[ok,total]

def main():
    report=read(P/'report.json')
    for name,h in report['bindings'].items():assert sha(ROOT/name)==h
    prior=read(OLD/'report.json');a=read(OLD/'audit.json');assert a['status']=='PASS_EQUAL_ROW_INTERVAL_FLOW_AUDIT' and a['report_sha256']==sha(OLD/'report.json')
    for name,h in prior['bindings'].items():assert sha(ROOT/name)==h
    tiny_audit(report['tiny']);bank=read(P.parent/'iv_path_geometry/inputs.json');counts=defaultdict(int);hist=defaultdict(int);skipped=0;body=0;scope=[];covariant=[];neg_hall=neg_key=None
    for d,old,saved in zip(bank['datasets'],prior['profiles'],report['profiles']):
        assert saved['name']==d['name'] and saved['status']=='FINISHED';labels=[x for x in range(83) if x!=d['head']];idx={x:i for i,x in enumerate(labels)};order=[idx[x] for x in d['order']];rank={x:i for i,x in enumerate(d['order'])};ss=[cell.normalize(raw[:2*len(raw)//3],d['head']) for raw in d['rows']];T=max(map(len,ss));obs=[0]*82
        for s in ss:
            for t,x in enumerate(s):obs[idx[x]]|=1<<t
        wanted=[j for j,c in enumerate(old['cases']) if c['result']['status']=='SAT_FINITE_MEMBERSHIP'];assert [c['prior_case'] for c in saved['cases']]==wanted;skipped+=len(old['cases'])-len(wanted);outcomes=[]
        for item in saved['cases']:
            oc=old['cases'][item['prior_case']];assert (item['depth'],item['edge'])==(oc['depth'],oc['edge']);p=[None]*82
            for x in d['order'][:item['depth']]:p[idx[x]]=idx[d['G'][x]]
            if item['edge'] is not None:p[idx[item['edge'][0]]]=idx[item['edge'][1]]
            rows=reconstruct(p,obs,T,labels,rank,oc['result']);assert digest(rows)==item['membership_sha256'];outcome=validate_matching(rows,p,order,item['matching']);counts[outcome]+=1;provided=sum(y is not None for y in p);outcomes.append((item['depth'],None if item['edge'] is None else [rank[x] for x in item['edge']],outcome))
            if outcome=='COMPLETE':
                G=[None]*83
                for x,y in enumerate(item['matching']['G']):G[labels[x]]=labels[y]
                A=[labels[x] for x in range(82) if rows[0]>>x&1];assert item['key_G']==G and item['key_A']==A and digest([d['head'],G,A])==item['key_sha256'];prefix,suffix=physical_replay(d['rows'],d['head'],G,A);assert prefix==item['prefix_body_replayed']==679 and suffix==item['suffix'] and suffix[1]==348;body+=prefix;hist[provided]+=1;scope.append(dict(dataset=d['name'],supplied_edges=provided,prefix_body=prefix,suffix=suffix))
                assert G==d['G'] # Post-fit diagnostic; never selection.
                if neg_key is None:neg_key=(rows,p,order,item['matching'])
            elif neg_hall is None:neg_hall=(rows,p,order,item['matching'])
        covariant.append(outcomes)
    for i in range(4):assert covariant[3*i]==covariant[3*i+1]
    assert sum(counts.values())==report['processed']==3330 and skipped==report['prior_infeasible_skipped']==30 and report['actual_jobs']==report['unknown_membership_search']=='UNRUN'
    for fixture,kind in [(neg_hall,'hall'),(neg_key,'key')]:
        rows,p,order,result=fixture;bad=dict(result)
        if kind=='hall':bad['heads']=bad['heads']+[999]
        else:bad['G']=bad['G'][:];bad['G'][0]=bad['G'][1]
        try:validate_matching(rows,p,order,bad)
        except AssertionError:pass
        else:raise AssertionError('damaged certificate admitted')
    out=dict(status='PASS_FIXED_TABLE_COMPLETION_AUDIT',tiny_cases=report['tiny']['cases'],profile_counts=dict(counts),supplied_edges_completion_histogram=dict(hist),completed_prefix_body_cells=body,negative_certificate_checks=2,completed_scopes=scope,report_sha256=sha(P/'report.json'),checker_sha256=sha(Path(__file__)),scope='Fixed canonical table only; all successful profiles supplied81/82 true edges. No blind recovery, other-table exclusion or actual fit.')
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
