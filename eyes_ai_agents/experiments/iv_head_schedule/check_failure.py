import copy,hashlib,json,random
from pathlib import Path
from check import physical_source,receipt_check,stage_check,fingerprint
from validation import boolean_oracle,oracle,cnf_check
from query_audit import check_queries,order
from independent_schema import Schema,generate,extended,semantics,passes
from independent_native import constraints,holds
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    s=json.loads((P/'inputs.json').read_text());r=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight.json').read_text());assert r['status']=='COMPLETE_N193' and not r['runtime_gate_passed'] and not r['source_gate_passed'] and r['records']==r['oracle_diagnostics']==[] and r['inputs_sha256']==sha(P/'inputs.json') and r['preflight_sha256']==sha(P/'preflight.json') and r['producer_sha256']==sha(P/'run.py')
    for path,h in s['bindings'].items():assert sha(ROOT/path)==h
    for path,h in s['runtime'].items():assert sha(Path(path))==h
    for name,j in s['jobs'].items():assert sha(P/j['path'])==j['sha256']
    prior=ROOT/'experiments/iv_native_cardinality';a=json.loads((prior/'audit.json').read_text());assert a['status']=='PASS_N192_NATIVE_CARDINALITY_AUDIT' and a['report_sha256']==sha(prior/'report.json')
    for name in ('encoding.py','independent_native.py','independent_schema.py','process.py','validation.py'):assert (P/name).read_bytes()==(prior/name).read_bytes()
    projection=json.loads((P/'projection.json').read_text());assert projection['status']=='PASS_N193_PRIMARY_PROJECTION' and projection['assignments']==12288
    for path,h in projection['bindings'].items():assert sha(P/path)==h
    pack=lambda x:json.dumps(x,separators=(',',':')).encode();projection_total=0
    for cap,record in enumerate(projection['receipts']):
        S=Schema(2,2,cap);obs=[(0,0,1),(1,1,0)];oldclauses=list(generate(S,obs));frames=list(constraints(S,obs));receipt=hashlib.sha256();positive=0
        for bits in range(1<<S.base):
            v=extended(S,[False]+[bool(bits&(1<<j)) for j in range(S.base)]);answer=semantics(S,v,obs);assert passes(v,oldclauses)==answer==all(holds(v,f) for f in frames);receipt.update(pack([bits,answer])+b'\n');positive+=answer;projection_total+=1
        assert record['receipt_sha256']==receipt.hexdigest() and record['tagged_formula_sha256']==hashlib.sha256(pack(frames)).hexdigest() and record['positive']==positive
    assert [x['name'] for x in pre['records']]==['zero','spin','php','limited','batch'] and [x['gate_passed'] for x in pre['records']]==[True,True,True,False,True];batch_result=None;batch_events=[]
    for item in pre['records']:
        events,result=receipt_check(item,s)
        if item['name'] in ('spin','php'):assert item['status']=='UNKNOWN_TIMEOUT' and item['requested_seconds']==1 and item['killed'] and item['reaped']
        elif item['name']=='limited':
            assert item['status']=='UNKNOWN_NONZERO_EXIT' and item['returncode']==3221225477 and not item['killed'] and item['reaped'] and item['requested_seconds']==7 and item['elapsed']<7 and events[-1]['event']=='SOLVE_ENTER' and not any(e['event']=='LIMITED_PROBE' for e in events) and result is None and not (P/'limited.result.json').exists()
        elif item['name']=='batch':stage_check(events,'batch');assert result['status']=='BATCH_COMPLETE';batch_result=result;batch_events=events
    batch=json.loads((P/s['jobs']['batch']['path']).read_text());rng=random.Random(193800);expected=[[[v if rng.randrange(2) else -v for v in rng.sample(range(1,7),3)] for _ in range(12)] for _ in range(64)];assert batch['booleans']==expected
    for C,answer in zip(expected,batch_result['booleans']):
        assert answer['sat']==boolean_oracle(C)
        if answer['sat']:assert all(any(answer['assignment'][abs(x)-1]==(x>0) for x in row) for row in C)
    rng=random.Random(193700);cards=[]
    for i in range(128):
        n=1+i%8;cards.append({'lits':[j+1 if rng.randrange(2) else -(j+1) for j in range(n)],'bound':i%(n+1),'bits':[bool(rng.randrange(2)) for _ in range(n)]})
    assert batch['cards']==cards and len(batch_result['cards'])==128 and all(answer==(sum(f['bits'][abs(x)-1]==(x>0) for x in f['lits'])<=f['bound']) for f,answer in zip(cards,batch_result['cards']))
    rng=random.Random(193900);tiny=[];sats=unsats=query_count=none_count=0
    for i in range(32):
        cap=1+i%2
        if i<16:rows=physical_source([7,7],193900+i,4,cap)['rows']
        else:
            rows=[]
            for _ in range(2):
                raw=[rng.randrange(4)]
                for _ in range(6):raw.append(rng.choice([x for x in range(4) if x!=raw[-1]]))
                rows.append(raw)
        tiny.append({'mode':'cipher','name':'tiny'+str(i),'n':4,'cap':cap,'rows':rows})
    assert tiny==batch['tiny'] and len(batch_result['tiny'])==32;checks=[]
    for job,answer in zip(tiny,batch_result['tiny']):
        exists=oracle(job['rows'],4,job['cap']);assert (answer['status']=='SAT')==exists;query_count+=check_queries(job,answer,batch_events);none_count+=sum(q['result'] is None for q in answer['queries'])
        if exists:check=cnf_check(job,answer);checks.append(check);sats+=1
        else:check=fingerprint(job);checks.append({'tiny_oracle_unsat':True});unsats+=1
        assert all(check[k]==answer[k] for k in ('variables','clauses','atmost_constraints','formula_sha256','observations_sha256'))
    assert pre['records'][-1]['independent_batch_checks']==checks
    corpus=json.loads((ROOT/'data/corpus.json').read_text());actual=[corpus['full'][n] for n in corpus['names']];lengths=list(map(len,actual));assert sum(lengths)==1036;views=[];physical=0
    for i,p in enumerate(s['sources']):
        assert p==physical_source(lengths,193001+i);physical+=sum(len(row)-1 for row in p['rows']);views.append({'name':'source'+str(i),'rows':p['rows']});pi=list(range(83));random.Random(193101+i).shuffle(pi);views.append({'name':'source'+str(i)+'_global','rows':[[pi[x] for x in row] for row in p['rows']],'pi':pi})
    assert views==s['source_views'];controls=json.loads((ROOT/'experiments/finnish_fixed_top/inputs.json').read_text());priorrows=json.loads((ROOT/'experiments/iv_reserve_bounds/report.json').read_text());pi=priorrows['global_permutation'];datasets=[{'name':'actual','rows':actual}]+[{'name':c['name'],'rows':c['rows']} for c in controls['controls'][:2]]+[{'name':'global','rows':[[pi[x] for x in row] for row in actual]}];assert datasets==s['datasets'] and r['unrun']==[v['name'] for v in views+datasets]
    for v in views+datasets:
        job=json.loads((P/s['jobs'][v['name']]['path']).read_text());assert job=={'mode':'cipher','name':v['name'],'n':83,'cap':30,'rows':[row[:2*len(row)//3] for row in v['rows']]} and not (P/(v['name']+'.stdout')).exists()
    for i,p in enumerate(s['sources']):
        name='head_oracle'+str(i);job=json.loads((P/s['jobs'][name]['path']).read_text());assert job=={'mode':'oracle','name':name,'n':83,'cap':30,'rows':[row[:2*len(row)//3] for row in p['rows']],'head':p['u']} and not (P/(name+'.stdout')).exists()
    damages=0;first_job,first_answer=next((j,a) for j,a in zip(tiny,batch_result['tiny']) if a['status']=='SAT')
    for field in ('head','assumption'):
        bad=copy.deepcopy(first_answer);bad['queries'][0][field]+=1
        try:check_queries(first_job,bad,batch_events)
        except AssertionError:damages+=1
        else:raise AssertionError('BAD_QUERY_ACCEPTED')
    events=[e for e in batch_events if not(e['event']=='QUERY_END' and e['name']==first_job['name'])]
    try:check_queries(first_job,first_answer,events)
    except AssertionError:damages+=1
    else:raise AssertionError('MISSING_QUERY_END_ACCEPTED')
    # Synthetic scheduling edge fixture, not an additional native solve.
    stats={'conflicts':0};qs=[{'round':1,'head':0,'requested_quantum':256,'result':None,'before':stats,'after':stats,'elapsed':0},{'round':1,'head':1,'requested_quantum':256,'result':False,'before':stats,'after':stats,'elapsed':0}];order(2,qs,'UNKNOWN')
    try:order(2,qs,'UNSAT_UNVERIFIED')
    except AssertionError:damages+=1
    else:raise AssertionError('UNKNOWN_HEAD_REMOVAL_ACCEPTED')
    out={'status':'PASS_N193_LIMITED_RUNTIME_FAILURE_AUDIT','runtime_gate_passed':False,'projection_assignments_rechecked':projection_total,'native_boolean_cases':64,'native_signed_card_cases':128,'native_tiny_cases':32,'tiny_sat':sats,'tiny_unsat_oracle':unsats,'completed_tiny_queries':query_count,'tiny_unknown_queries':none_count,'hard_limited_returncode':3221225477,'hard_limited_hex':'0xc0000005','hard_limited_probe_returns':0,'full_source_fits':0,'actual_control_fits':0,'supplied_head_oracle_fits':0,'physical_source_body_cells_checked':physical,'damage_cases':damages,'report_sha256':sha(P/'report.json'),'checker_sha256':sha(P/'check_failure.py'),'query_checker_sha256':sha(P/'query_audit.py'),'process_schema_checker_sha256':sha(P/'check.py'),'scope':'Limited-budget runtime fails hard fixture before first probe result; exact cause unknown. Tiny assumption queries do not validate exhausted-budget path. No cipher exclusion/key/language/solution.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
