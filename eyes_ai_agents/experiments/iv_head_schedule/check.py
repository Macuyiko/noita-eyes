"""Independent schema/key/process audit; no native solver or worker imports."""
import copy,hashlib,json,random
from pathlib import Path
from independent_schema import Schema,generate,tokens,extended,semantics,passes,values
from independent_native import constraints,holds
from validation import boolean_oracle,oracle,cnf_check
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
pack=lambda x:json.dumps(x,separators=(',',':')).encode()
digest=lambda x:hashlib.sha256(pack(x)).hexdigest()

def physical_source(lengths,seed,n=83,cap=30):
    rng=random.Random(seed);C=list(range(n));rng.shuffle(C);R=list(range(n-1));rng.shuffle(R);active=sorted(rng.sample(range(n-1),cap));rows=[];selected=[]
    for N in lengths:
        h=rng.randrange(n);ss=[rng.choice(active) for _ in range(N-1)];pos={x:j for j,x in enumerate(C)};u=C[0];pos[u],pos[h]=pos[h],0;row=[h]
        for s in ss:
            before=next(x for x,p in pos.items() if p==0);after=next(x for x,p in pos.items() if p==s+1);row.append(after);pos[before],pos[after]=s+1,0
            for x in pos:
                if pos[x]:pos[x]=1+R[pos[x]-1]
        rows.append(row);selected.append(ss)
    G=[C[0] if x==C[0] else C[R[C.index(x)-1]+1] for x in range(n)];A=sorted(C[s+1] for s in active)
    return {'seed':seed,'C':C,'R':R,'S':active,'rows':rows,'selected':selected,'u':C[0],'G':G,'A':A,'key_sha256':digest([C,R,active])}

def fingerprint(job):
    n=job['n'];rows=job['rows'];S=Schema(n,max(map(len,rows))-2,job['cap']);obs=[(u,t,x) for u in range(n) for row in rows for t,x in enumerate(tokens(row,u,n))];h=hashlib.sha256();count=0
    cards=0
    for frame in constraints(S,obs):h.update(pack(frame)+b'\n');count+=frame[0]=='clause';cards+=frame[0]=='atmost'
    return {'variables':S.base,'clauses':count,'atmost_constraints':cards,'formula_sha256':h.hexdigest(),'observations_sha256':digest(obs)}

def receipt_check(r,src):
    name=r['name'];assert r['job_sha256']==src['jobs'][name]['sha256'] and r['elapsed']>=0
    command=[list(src['runtime'])[0],'-B',str(P/'worker.py'),str(P/src['jobs'][name]['path']),str(P/(name+'.result.json'))];assert r['command']==command
    if r['requested_seconds']==0:
        assert name=='zero' and r['status']=='UNKNOWN_ZERO_BUDGET' and not r['launched'] and not r['reaped'] and not (P/(name+'.stdout')).exists();return [],None
    assert r['launched'] and r['reaped'] and r['end_monotonic']>=r['after_launch_monotonic']>=r['start_monotonic'] and abs(r['elapsed']-(r['end_monotonic']-r['start_monotonic']))<1e-8 and abs(r['communicate_timeout']-max(0,r['requested_seconds']-r['after_launch_monotonic']+r['start_monotonic']))<1e-8
    for k in ('stdout','stderr'):assert sha(P/r[k])==r[k+'_sha256']
    events=[json.loads(line) for line in (P/r['stdout']).read_text().splitlines()];assert events[0]['event']=='WORKER_ENTER' and events[0]['job_sha256']==r['job_sha256'] and events[0]['runtime']==src['runtime'] and events[0]['python']=='3.11.14' and events[0]['pysat']=='1.9.dev17';assert all(events[j]['time']<=events[j+1]['time'] for j in range(len(events)-1))
    if r['status']=='UNKNOWN_TIMEOUT':
        assert r['killed'] and r['elapsed']>=r['requested_seconds'] and r['returncode'] is not None;return events,None
    if r['status']=='UNKNOWN_NONZERO_EXIT':assert not r['killed'] and r['returncode']!=0;return events,None
    assert r['status']=='PROCESS_EXIT0' and not r['killed'] and r['returncode']==0 and events[-1]['event']=='END';path=P/(name+'.result.json');assert sha(path)==events[-1]['result_sha256']==r['result_sha256'];return events,json.loads(path.read_text())

def stage_check(events,mode):
    assert events[0]['event']=='WORKER_ENTER' and events[0]['mode']==mode and events[-1]['event']=='END'
    loaded=[e for e in events if e['event']=='FORMULA_DONE'];entered=[e for e in events if e['event']=='SOLVE_ENTER']
    expected=32 if mode=='batch' else 1;assert len(loaded)==len(entered)==expected
    assert [e['name'] for e in loaded]==[e['name'] for e in entered] and all(a['time']<=b['time'] for a,b in zip(loaded,entered))
    if mode=='batch':assert any(e['event']=='BOOLEAN_BATCH_DONE' and e['count']==64 for e in events) and any(e['event']=='CARD_BATCH_DONE' and e['count']==128 for e in events)

def main():
    s=json.loads((P/'inputs.json').read_text());r=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight.json').read_text());assert r['status']=='COMPLETE_N193' and r['inputs_sha256']==sha(P/'inputs.json') and r['preflight_sha256']==sha(P/'preflight.json') and r['producer_sha256']==sha(P/'run.py')
    for path,h in s['bindings'].items():assert sha(ROOT/path)==h
    for path,h in s['runtime'].items():assert sha(Path(path))==h
    for name,j in s['jobs'].items():assert sha(P/j['path'])==j['sha256']
    old=ROOT/'experiments/iv_membership_sat_fixed';old_audit=json.loads((old/'audit.json').read_text());assert old_audit['status']=='PASS_N191_JOINT_MEMBERSHIP_SAT_AUDIT' and old_audit['report_sha256']==sha(old/'report.json') and not old_audit['source_gate_passed']
    for name in ('independent_schema.py','process.py'):assert (P/name).read_bytes()==(old/name).read_bytes()
    proj=json.loads((P/'projection.json').read_text());assert proj['status']=='PASS_N193_PRIMARY_PROJECTION' and proj['assignments']==12288;projection_count=0;obs=[(0,0,1),(1,1,0)]
    for cap,record in enumerate(proj['receipts']):
        S=Schema(2,2,cap);C=list(generate(S,obs));frames=list(constraints(S,obs));h=hashlib.sha256();positive=0
        for bits in range(1<<S.base):
            v=extended(S,[False]+[bool(bits&(1<<j)) for j in range(S.base)]);answer=semantics(S,v,obs);assert passes(v,C)==answer==all(holds(v,f) for f in frames);h.update(pack([bits,answer])+b'\n');positive+=answer;projection_count+=1
        assert record=={'cap':cap,'primary_assignments':4096,'positive':positive,'receipt_sha256':h.hexdigest(),'tagged_formula_sha256':digest(frames)}
    for path,h in proj['bindings'].items():assert sha(P/path)==h
    # Postfit edge supplement: empty support, no observed units, no model/gate change.
    S=Schema(2,2,0);v=values(S,0,[0,1],[]);assert passes(v,generate(S,[])) and all(holds(v,f) for f in constraints(S,[]))
    d=json.loads((ROOT/'data/corpus.json').read_text());actual=[d['full'][name] for name in d['names']];lengths=list(map(len,actual));assert sum(lengths)==1036;assert len(s['sources'])==2;views=[];truekeys={};physical=0
    for i,p in enumerate(s['sources']):
        expected=physical_source(lengths,193001+i);assert p==expected;name='source'+str(i);views.append({'name':name,'rows':p['rows']});truekeys[name]={'u':p['u'],'G':p['G'],'A':p['A']};physical+=sum(len(row)-1 for row in p['rows']);pi=list(range(83));random.Random(193101+i).shuffle(pi);G=[0]*83
        for x in range(83):G[pi[x]]=pi[p['G'][x]]
        globalname=name+'_global';views.append({'name':globalname,'rows':[[pi[x] for x in row] for row in p['rows']],'pi':pi});truekeys[globalname]={'u':pi[p['u']],'G':G,'A':sorted(pi[x] for x in p['A'])}
    assert views==s['source_views'];assert not ({p['key_sha256'] for p in s['sources']}&{p['key_sha256'] for p in json.loads((old/'inputs.json').read_text())['sources']})
    controls=json.loads((ROOT/'experiments/finnish_fixed_top/inputs.json').read_text());prior=json.loads((ROOT/'experiments/iv_reserve_bounds/report.json').read_text());pi=prior['global_permutation'];datasets=[{'name':'actual','rows':actual}]+[{'name':c['name'],'rows':c['rows']} for c in controls['controls'][:2]]+[{'name':'global','rows':[[pi[x] for x in row] for row in actual]}];assert s['datasets']==datasets
    for v in views+datasets:
        job=json.loads((P/s['jobs'][v['name']]['path']).read_text());assert job=={'mode':'cipher','name':v['name'],'n':83,'cap':30,'rows':[row[:2*len(row)//3] for row in v['rows']]} and sum(len(row)-1 for row in job['rows'])==679
    rng=random.Random(193800);booleans=[[[v if rng.randrange(2) else -v for v in rng.sample(range(1,7),3)] for _ in range(12)] for _ in range(64)];rng=random.Random(193900);tiny=[]
    for i in range(32):
        cap=1+i%2
        if i<16:rows=physical_source([7,7],193900+i,4,cap)['rows']
        else:
            rows=[]
            for _ in range(2):
                row=[rng.randrange(4)]
                for _ in range(6):row.append(rng.choice([x for x in range(4) if x!=row[-1]]))
                rows.append(row)
        tiny.append({'mode':'cipher','name':'tiny'+str(i),'n':4,'cap':cap,'rows':rows})
    rng=random.Random(193700);cards=[]
    for i in range(128):
        n=1+i%8;cards.append({'lits':[j+1 if rng.randrange(2) else -(j+1) for j in range(n)],'bound':i%(n+1),'bits':[bool(rng.randrange(2)) for _ in range(n)]})
    batch=json.loads((P/s['jobs']['batch']['path']).read_text());assert batch=={'mode':'batch','booleans':booleans,'cards':cards,'tiny':tiny};assert [x['name'] for x in pre['records']]==['zero','spin','php','batch'] and pre['gate_passed']==r['runtime_gate_passed']==True
    tiny_sats=tiny_unsats=0;batch_checks=[]
    for item in pre['records']:
        events,result=receipt_check(item,s);assert item['gate_passed']
        if item['name']=='zero':assert not events
        elif item['name'] in ('spin','php'):assert item['status']=='UNKNOWN_TIMEOUT' and item['requested_seconds']==1 and item['killed'] and (item['name']!='php' or any(e['event']=='SOLVE_ENTER' for e in events))
        else:
            assert item['requested_seconds']==30 and result['status']=='BATCH_COMPLETE' and len(result['booleans'])==64 and len(result['tiny'])==32;stage_check(events,'batch');assert [e['name'] for e in events if e['event']=='FORMULA_DONE']==[j['name'] for j in tiny]
            for C,b in zip(booleans,result['booleans']):
                assert b['sat']==boolean_oracle(C)
                if b['sat']:assert all(any(b['assignment'][abs(x)-1]==(x>0) for x in row) for row in C)
            assert len(result['cards'])==128 and all(answer==(sum(f['bits'][abs(x)-1]==(x>0) for x in f['lits'])<=f['bound']) for f,answer in zip(cards,result['cards']))
            for job,answer in zip(tiny,result['tiny']):
                exists=oracle(job['rows'],4,job['cap']);assert (answer['status']=='SAT')==exists
                if exists:
                    tiny_sats+=1;check=cnf_check(job,answer);batch_checks.append(check)
                else:tiny_unsats+=1;check=fingerprint(job);batch_checks.append({'tiny_oracle_unsat':True});assert answer['status']=='UNSAT_UNVERIFIED'
                assert all(check[k]==answer[k] for k in ('variables','clauses','atmost_constraints','formula_sha256','observations_sha256'))
            assert item['independent_batch_checks']==batch_checks
    names=[v['name'] for v in views];assert [x['name'] for x in r['records'][:4]]==names;summary=[];knownclauses=0;sourcegate=True;returnedkeys=0
    for rec in r['records']:
        name=rec['name'];assert rec['requested_seconds']==120;events,result=receipt_check(rec,s);job=json.loads((P/s['jobs'][name]['path']).read_text());loaded=[e for e in events if e['event']=='FORMULA_DONE'];entered=any(e['event']=='SOLVE_ENTER' for e in events);truth=None
        if name in names:
            truth=cnf_check(job,truekeys[name]);knownclauses+=truth['clauses'];assert truth['clauses']==1282932 and truth['atmost_constraints']==257 and truth['variables']==14442
        if loaded:
            meta=truth if truth is not None else fingerprint(job);assert len(loaded)==1 and all(meta[k]==loaded[0][k] for k in ('variables','clauses','atmost_constraints','formula_sha256','observations_sha256'))
        detail={'name':name,'process_status':rec['status'],'requested_seconds':120,'elapsed':rec['elapsed'],'returncode':rec['returncode'],'reaped':rec['reaped'],'last_stage':events[-1]['event'],'entered_native_solve':entered,'known_truth_cnf_checked':truth is not None,'stats':'UNAVAILABLE' if result is None else result.get('stats')};ok=result is not None and result['status']=='SAT'
        if ok:
            stage_check(events,'cipher');keycheck=cnf_check(job,result);assert all(keycheck[k]==result[k] for k in ('variables','clauses','atmost_constraints','formula_sha256','observations_sha256')) and rec['independent_key_check']==keycheck;returnedkeys+=1;detail['normalized_key_sha256']=keycheck['normalized_key_sha256']
            if name in names:detail['matches_supplied_u_G_A']=all(result[k]==truekeys[name][k] for k in ('u','G','A'))
        else:assert 'independent_key_check' not in rec
        if name in names:assert rec['decision_gate_passed']==ok;sourcegate=sourcegate and ok
        summary.append(detail);print('Audited',name,rec['status'],flush=True)
    assert sourcegate==r['source_gate_passed']
    if sourcegate:assert len(r['records'])==8 and [x['name'] for x in r['records'][4:]]==[x['name'] for x in datasets] and r['unrun']==[]
    else:assert len(r['records'])==4 and r['unrun']==[x['name'] for x in datasets] and all(not (P/(x['name']+'.stdout')).exists() for x in datasets)
    damages=0
    for field in ('status','reaped','job_sha256'):
        bad=copy.deepcopy(pre['records'][1]);bad[field]='SAT' if field=='status' else (False if field=='reaped' else '0'*64)
        try:receipt_check(bad,s)
        except AssertionError:damages+=1
        else:raise AssertionError('BAD_PROCESS_RECEIPT_ACCEPTED')
    batch_events,_=receipt_check(pre['records'][3],s)
    for mode in ('premature_end','missing_solve'):
        bad=copy.deepcopy(batch_events)
        if mode=='premature_end':bad.pop()
        else:bad.pop(next(j for j,e in enumerate(bad) if e['event']=='SOLVE_ENTER'))
        try:stage_check(bad,'batch')
        except AssertionError:damages+=1
        else:raise AssertionError('BAD_STAGE_SEQUENCE_ACCEPTED')
    batch_answers=json.loads((P/'batch.result.json').read_text())['tiny'];first_job,firstsat=next((job,answer) for job,answer in zip(tiny,batch_answers) if answer['status']=='SAT');bad=copy.deepcopy(firstsat);bad['G'][0]=bad['G'][1]
    try:cnf_check(first_job,bad)
    except AssertionError:damages+=1
    else:raise AssertionError('BAD_KEY_ACCEPTED')
    # Exact source worker input schema excludes truth and suffix.
    job=json.loads((P/s['jobs']['source0']['path']).read_text());bad=copy.deepcopy(job);bad['truth']=truekeys['source0']
    try:assert set(bad)=={'mode','name','n','cap','rows'}
    except AssertionError:damages+=1
    else:raise AssertionError('TRUTH_LEAK_ACCEPTED')
    # A changed native AtMost1 bound must reject a valid permutation row.
    S=Schema(4,5,first_job['cap']);v=values(S,firstsat['u'],firstsat['G'],firstsat['A'])
    try:assert holds(v,['atmost',S.p[0],0])
    except AssertionError:damages+=1
    else:raise AssertionError('BAD_NATIVE_BOUND_ACCEPTED')
    out={'status':'PASS_N193_NATIVE_CARDINALITY_AUDIT','runtime_gate_passed':True,'source_gate_passed':sourcegate,'summary':summary,'projection_assignments':projection_count,'postfit_empty_support_edge_checks':1,'native_boolean_cases':64,'native_signed_card_cases':128,'native_tiny_cases':32,'tiny_sat':tiny_sats,'tiny_unsat_exhaustive_oracle':tiny_unsats,'physical_source_body_cells':physical,'known_source_clauses_checked':knownclauses,'known_source_atmost_checked':4*257,'returned_full_keys':returnedkeys,'actual_control_fits':len(r['records'])-4,'damage_cases':damages,'report_sha256':sha(P/'report.json'),'inputs_sha256':sha(P/'inputs.json'),'checker_sha256':sha(P/'check.py'),'scope':'Projected native representation and runtime/source audit. No unproved native UNSAT/timeouts as exclusions, no historical mechanism/language/plaintext/solution. N191 failures preserved.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
