import copy,gzip,hashlib,itertools,json,random
from pathlib import Path
from audit_core import validate,capacity_oracle,capacity_check
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
digest=lambda x:hashlib.sha256(json.dumps(x,separators=(',',':')).encode()).hexdigest()
LIMITS={'tests':100000000,'states':1000000,'seconds':60}

def streams(rows,u):
    result=[]
    for raw in rows:
        own={c:c for c in range(83) if c!=u};top=u;out=[]
        for j,c in enumerate(raw):
            if j==0:
                if c!=u:own[u]=own.pop(c)
            else:
                assert c!=top;x=own.pop(c);out.append(x);own[top]=x
            top=c
        result.append(out)
    return result

def problem(rows,u,a):
    st=streams(rows,u);events={x:[] for x in range(83) if x!=u}
    for raw,row in zip(rows,st):
        for j in range(1,len(raw)*2//3):events[row[j-1]].append(a*(j-1)%82)
    labels=sorted(events,key=lambda c:(-len(set(events[c])),-len(events[c]),c));return {'head':u,'stride':a,'labels':labels,'times':[sorted(set(events[c])) for c in labels],'full_streams_sha256':digest(st)}

def load(rec):
    p=P/rec['artifact']['path'];assert sha(p)==rec['artifact']['sha256']
    with gzip.open(p,'rt',encoding='utf8') as f:r=json.load(f)
    s=r['search'];assert all(s[k]==rec[k] for k in ('status','tests','states','seconds')) and rec['closed_nodes']==len(s['nodes']);return r

def main():
    src=json.loads((P/'inputs.json').read_text());report=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight.json').read_text());assert report['status']=='COMPLETE_N187' and report['inputs_sha256']==sha(P/'inputs.json') and report['preflight_sha256']==sha(P/'preflight.json') and src['limits']==LIMITS
    for path,h in src['bindings'].items():assert sha(ROOT/path)==h
    assert src['bindings']['data/corpus.json']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';oldp=ROOT/'experiments/iv_reserve_bounds';old=json.loads((oldp/'report.json').read_text());oa=json.loads((oldp/'audit.json').read_text());assert oa['status']=='PASS_IV_RESERVE_BOUNDS_AUDIT' and oa['report_sha256']==sha(oldp/'report.json') and oa['checker_sha256']==sha(oldp/'check.py')
    receipt=hashlib.sha256();capacity_cases=0
    def capacity_fixture(n,U,S,cap,rr):
        nonlocal capacity_cases
        R=set(range(len(rr)));observed=capacity_check(rr+[0]*(n-len(rr)),R,U,S,n,cap);assert observed==capacity_oracle(rr,U,S,n,cap);receipt.update(json.dumps([n,sorted(U),sorted(S),cap,rr,observed],separators=(',',':')).encode()+b'\n');capacity_cases+=1
    for Ub in range(16):
        U={j for j in range(4) if Ub>>j&1}
        for Sb in range(16):
            S={j for j in range(4) if Sb>>j&1}
            for cap in range(5):
                for rr in itertools.product(range(3),repeat=4-len(U)):capacity_fixture(4,U,S,cap,list(rr))
    rng=random.Random(185700)
    for i in range(128):
        n=6+2*(i%2);U=set(rng.sample(range(n),rng.randrange(n+1)));S=set(rng.sample(range(n),rng.randrange(n+1)));cap=rng.randrange(n+1);rr=[rng.randrange(n//2+1) for _ in range(n-len(U))];capacity_fixture(n,U,S,cap,rr)
    assert pre['capacity_cases']==capacity_cases==20608 and pre['capacity_receipt_sha256']==receipt.hexdigest()
    rng=random.Random(185900);cases=[]
    for i in range(48):
        parity=i>=24;n=4+2*(i%3) if parity else 4+i%3;pool=list(range(0,n,2)) if parity else list(range(n));cases.append({'n':n,'cap':1+i%(n-1),'times':[sorted(rng.sample(pool,rng.randrange(len(pool)+1))) for _ in range(n)],'parity':parity})
    cases.extend([{'n':5,'cap':2,'times':[[0,4],[3,4],[3,4],[0],[0]],'parity':False},{'n':10,'cap':2,'times':[[0,8],[6,8],[6,8],[0],[0],[],[],[],[],[]],'parity':True}]);assert len(pre['cases'])==len(cases)==50;oracles=nodes=0
    for c,item in zip(cases,pre['cases']):
        assert c==item['case'];n=c['n'];T=c['times'];count=0
        for q in itertools.permutations(range(n)):count+=len({(q[x]+t)%n for x,ts in enumerate(T) for t in ts})<=c['cap'];oracles+=1
        assert count==item['oracle_count'] and item['result']['status']!='UNKNOWN' and (item['result']['status']=='SAT')==bool(count);nodes+=validate(item['result'],T,n,c['cap'],LIMITS,c['parity'])
    assert len(pre['budget_cases'])==2 and pre['damages']==3
    for k,r in enumerate(pre['budget_cases']):validate(r,[[0],[0],[0]],3,2,{**LIMITS,'tests':k});assert r['status']=='UNKNOWN'
    damages=0
    for kind in range(3):
        item=pre['cases'][-2] if kind!=1 else next(x for x in pre['cases'] if x['result']['status']=='SAT');bad=copy.deepcopy(item['result'])
        if kind==0:bad['times'][0]=[]
        elif kind==1:bad['q'][1]=bad['q'][0]
        else:next(v for v in bad['nodes'] if v['children'])['children'].pop()
        try:validate(bad,item['case']['times'],item['case']['n'],item['case']['cap'],LIMITS,item['case']['parity'])
        except AssertionError:damages+=1
        else:raise AssertionError('DAMAGE_ACCEPTED')
    previous=ROOT/'experiments/iv_reserve_domains';pa=json.loads((previous/'audit.json').read_text());assert pa['status']=='PASS_IV_RESERVE_DOMAINS_AUDIT' and not pa['source_gate_passed'] and pa['report_sha256']==sha(previous/'report.json')
    assert (P/'search.py').read_bytes()==(previous/'search.py').read_bytes() and (P/'audit_core.py').read_bytes()==(previous/'audit_core.py').read_bytes()
    d=json.loads((ROOT/'data/corpus.json').read_text());actual=[d['full'][name] for name in d['names']];lengths=list(map(len,actual));assert sum(lengths)==1036 and sum(N*2//3-1 for N in lengths)==679;assert len(src['sources'])==2;views=[];known=0
    for i,p in enumerate(src['sources']):
        rng=random.Random(187001+i);C=list(range(83));rng.shuffle(C);S=sorted(rng.sample(range(1,83),30));a=i+1;assert p['C']==C and p['S']==S and p['stride']==a and p['seed']==187001+i and p['key_sha256']==digest([C,a,S])
        for N,raw,ss in zip(lengths,p['rows'],p['selectors']):
            h=rng.randrange(83);selected=[rng.choice(S) for _ in range(N-1)];assert selected==ss;top=C[0];reserve=C[1:]
            if h!=top:j=reserve.index(h);reserve[j],top=top,reserve[j]
            output=[h]
            for s in ss:
                output.append(reserve[s-1]);reserve[s-1],top=top,reserve[s-1];next_reserve=[None]*82
                for j,card in enumerate(reserve):next_reserve[(j+a)%82]=card
                reserve=next_reserve;known+=1
            assert output==raw
        views.append({'name':'source'+str(i),'rows':p['rows'],'head':C[0],'stride':a});pi=list(range(83));random.Random(187101+i).shuffle(pi);views.append({'name':'source'+str(i)+'_global','rows':[[pi[x] for x in row] for row in p['rows']],'head':pi[C[0]],'stride':a,'pi':pi})
    assert views==src['source_views'];controls=json.loads((ROOT/'experiments/finnish_fixed_top/inputs.json').read_text());pi=old['global_permutation'];datasets=[{'name':'actual','rows':actual},{'name':'joint0','rows':controls['controls'][0]['rows']},{'name':'joint1','rows':controls['controls'][1]['rows']},{'name':'global','rows':[[pi[x] for x in row] for row in actual]}];assert src['datasets']==datasets
    assert report['source_gate_passed'] and report['source_fits']==4 and report['actual_control_fits']==664 and report['unrun']==[] and len(report['records'])==668
    summary=[];closed=0
    for j,(view,rec) in enumerate(zip(views,report['records'][:4])):
        assert rec['name']==view['name'];saved=load(rec);pr=problem(view['rows'],view['head'],view['stride']);assert saved['problem']==pr;r=saved['search'];closed+=validate(r,pr['times'],82,30,LIMITS,view['stride']==2);detail={'name':rec['name'],'status':r['status'],'tests':r['tests'],'states':r['states'],'closed_nodes':len(r['nodes']),'capacity_calls':r['capacity_calls'],'capacity_prunes':r['capacity_prunes'],'domain_capacity_checks':r['domain_capacity_checks'],'domain_capacity_prunes':r['domain_capacity_prunes']};assert r['capacity_prunes']==sum(v.get('kind')=='capacity' for v in r['nodes']) and r['capacity_calls']==(r['states'] if view['stride']==2 else 0) and 0<=r['domain_capacity_prunes']<=r['domain_capacity_checks']<=r['tests']
        source=src['sources'][j//2];C=source['C'];labels=pr['labels'];trueq=[C.index(c)-1 for c in labels] if j%2==0 else [C.index(view['pi'].index(c))-1 for c in labels];offset=trueq[r['anchor']];trueq=[(q-offset)%82 for q in trueq];trueS=sorted((s-1-offset)%82 for s in source['S']);assert sorted(trueq)==list(range(82)) and all((trueq[x]+t)%82 in trueS for x,T in enumerate(pr['times']) for t in T)
        detail['true_key_supplied_check_only']=True
        if r['status']=='SAT':
            st=streams(view['rows'],view['head']);q=dict(zip(labels,r['q']));support=set(r['support']);detail['key_sha256']=digest([view['head'],view['stride'],labels,r['q'],r['support']]);detail['matches_normalized_supplied_q']=r['q']==trueq;detail['matches_supplied_support']=r['support']==trueS;detail['suffix_membership']=sum((q[x]+view['stride']*t)%82 in support for raw,row in zip(view['rows'],st) for t,x in enumerate(row) if t>=len(raw)*2//3-1)
        else:raise AssertionError('SOURCE_GATE_NOT_SAT')
        summary.append(detail)
    assert all(s['status']=='SAT' for s in summary) and len(list(P.glob('*.json.gz')))==668
    jobs=[];aggregates=[];first_actual=None;index=4
    for dataset in datasets:
        aggregate={'name':dataset['name'],'classes':{}}
        for a in (1,2):
            counts={};tests=states=closed_count=0;maximum=0
            for u in range(83):
                rec=report['records'][index];index+=1;assert rec['name']==dataset['name']+'_a'+str(a)+'_u'+str(u);saved=load(rec);pr=problem(dataset['rows'],u,a);assert saved['problem']==pr;r=saved['search'];count=validate(r,pr['times'],82,30,LIMITS,a==2);closed_count+=count;tests+=r['tests'];states+=r['states'];maximum=max(maximum,r['tests']);counts[r['status']]=counts.get(r['status'],0)+1
                assert r['capacity_calls']==(r['states'] if a==2 else 0) and r['capacity_prunes']==sum(v.get('kind')=='capacity' for v in r['nodes']) and 0<=r['domain_capacity_prunes']<=r['domain_capacity_checks']<=r['tests']
                job={'name':rec['name'],'status':r['status'],'verified_closed_nodes':count,'tests_reported':r['tests'],'artifact_sha256':rec['artifact']['sha256']}
                if r['status']=='SAT':job['key_sha256']=digest([u,a,pr['labels'],r['q'],r['support']])
                jobs.append(job)
                if dataset['name']=='actual' and first_actual is None and r['status']=='UNSAT':first_actual=(saved,pr,a)
                if u%20==0:print('Audited',rec['name'],counts,flush=True)
            aggregate['classes'][str(a)]={'counts':counts,'tests_reported':tests,'states_reported':states,'closed_nodes_checked':closed_count,'max_branch_tests':maximum,'all_heads_excluded':counts.get('UNSAT',0)+counts.get('UNSAT_ANCHOR',0)==83}
        aggregate['both_representatives_excluded']=all(x['all_heads_excluded'] for x in aggregate['classes'].values());aggregates.append(aggregate)
    assert index==668
    # Damage a full actual certificate: reject a missing branch or false domain.
    assert first_actual is not None;saved,pr,a=first_actual
    for mode in range(2):
        bad=copy.deepcopy(saved['search'])
        if mode==0:
            branched=next((v for v in bad['nodes'] if v['children']),None)
            if branched is not None:branched['children'].pop()
            else:bad['nodes'][bad['root']]['c']=bad['anchor']
        else:bad['times'][0]=[]
        try:validate(bad,pr['times'],82,30,LIMITS,a==2)
        except AssertionError:damages+=1
        else:raise AssertionError('BAD_ACTUAL_CERTIFICATE_ACCEPTED')
    # Reject a false capacity leaf at a known feasible root state.
    # Use a stride2 source root whose supplied key certifies capacity feasibility.
    saved=load(report['records'][2]);pr=saved['problem'];bad=copy.deepcopy(saved['search']);anchor=bad['anchor'];bad['nodes']=[{'R':hex(((1<<82)-1)^(1<<anchor)),'U':'0x1','S':hex(sum(1<<t for t in pr['times'][anchor])),'kind':'capacity','c':None,'children':[]}];bad['states']=1;bad['root']=0;bad['status']='UNSAT';bad.pop('limit',None)
    try:validate(bad,pr['times'],82,30,LIMITS,True)
    except AssertionError:damages+=1
    else:raise AssertionError('FALSE_CAPACITY_REFUTATION_ACCEPTED')
    out={'status':'PASS_IV_RESERVE_BUDGET_AUDIT','source_gate_passed':True,'source_summary':summary,'dataset_summary':aggregates,'jobs':jobs,'capacity_cases':capacity_cases,'capacity_receipt_sha256':receipt.hexdigest(),'tiny_cases':50,'tiny_q_oracles':oracles,'tiny_closed_nodes':nodes,'source_closed_nodes':closed,'known_source_body_cells':known,'damage_cases':damages,'actual_control_fits':664,'report_sha256':sha(P/'report.json'),'inputs_sha256':sha(P/'inputs.json'),'checker_sha256':sha(P/'check.py'),'audit_core_sha256':sha(P/'audit_core.py'),'scope':'Independent full prefix q/support feasibility certificates only. Historical mechanism/key, language, plaintext and solution unestablished; prior failed gates preserved.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='jobs'}),flush=True)
if __name__=='__main__':main()
