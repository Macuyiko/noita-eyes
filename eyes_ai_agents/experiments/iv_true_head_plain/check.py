import copy,hashlib,json
from pathlib import Path
from audit_reference import physical_source,receipt_check,fingerprint
from validation import boolean_oracle,cnf_check
from query_reference import fixed_exists
from independent_schema import Schema,tokens
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
FIELDS=('variables','clauses','atmost_constraints','formula_sha256','observations_sha256')

def assumption_stage(job,answer,events):
    name=job['name'];S=Schema(job['n'],max(map(len,job['rows']))-2,job['cap']);loaded=[e for e in events if e['event']=='FORMULA_DONE' and e['name']==name];entered=[e for e in events if e['event']=='SOLVE_ENTER' and e['name']==name];assert len(loaded)==len(entered)==1
    for event in loaded+entered:assert event['assumed_head']==job['head'] and event['assumption']==S.z[job['head']]
    assert loaded[0]['time']<=entered[0]['time']
    if answer is not None:
        assert answer['assumed_head']==job['head'] and answer['assumption']==S.z[job['head']]
        if answer['status']=='SAT':assert answer['u']==job['head']
    return loaded[0]

def main():
    s=json.loads((P/'inputs.json').read_text());r=json.loads((P/'report.json').read_text());pre=json.loads((P/'preflight.json').read_text());assert r['status']=='COMPLETE_N194_ORACLE_ONLY' and r['runtime_gate_passed'] and r['actual_control_fits']==0 and r['inputs_sha256']==sha(P/'inputs.json') and r['preflight_sha256']==sha(P/'preflight.json') and r['producer_sha256']==sha(P/'run.py') and not s['actual_fits_authorized'] and s['oracle_seconds']==30
    for path,h in s['bindings'].items():assert sha(ROOT/path)==h
    for path,h in s['runtime'].items():assert sha(Path(path))==h
    for name,j in s['jobs'].items():assert sha(P/j['path'])==j['sha256']
    prior=ROOT/'experiments/iv_native_cardinality';a=json.loads((prior/'audit.json').read_text());old=json.loads((prior/'inputs.json').read_text());oldreport=json.loads((prior/'report.json').read_text());assert a['status']=='PASS_N192_NATIVE_CARDINALITY_AUDIT' and a['report_sha256']==sha(prior/'report.json') and not a['source_gate_passed']
    for name in ('encoding.py','independent_native.py','independent_schema.py','process.py','validation.py'):assert (P/name).read_bytes()==(prior/name).read_bytes()
    assert 'conf_budget' not in (P/'worker.py').read_text() and 'solve_limited' not in (P/'worker.py').read_text()
    d=json.loads((ROOT/'data/corpus.json').read_text());lengths=[len(d['full'][n]) for n in d['names']];assert sum(lengths)==1036;physical=0
    for i,p in enumerate(old['sources']):assert p==physical_source(lengths,192001+i);physical+=sum(len(row)-1 for row in p['rows'])
    assert len(s['views'])==4 and set(s['jobs'])=={'zero','spin','php','batch'}|{v['name'] for v in s['views']}
    for i,v in enumerate(s['views']):
        oldview=old['source_views'][i];assert v=={'name':'oracle_'+oldview['name'],'source_name':oldview['name'],'rows':oldview['rows']};key=s['truekeys'][v['name']];p=old['sources'][i//2];expected={'u':p['u'],'G':p['G'],'A':p['A']}
        if i%2:
            pi=oldview['pi'];G=[0]*83
            for x in range(83):G[pi[x]]=pi[p['G'][x]]
            expected={'u':pi[p['u']],'G':G,'A':sorted(pi[x] for x in p['A'])}
        assert key==expected;job=json.loads((P/s['jobs'][v['name']]['path']).read_text());oldjob=json.loads((prior/old['jobs'][oldview['name']]['path']).read_text());assert job=={**oldjob,'name':v['name'],'mode':'oracle','head':key['u']} and sum(len(row)-1 for row in job['rows'])==679
    batch=json.loads((P/s['jobs']['batch']['path']).read_text());oldbatch=json.loads((prior/old['jobs']['batch']['path']).read_text());tiny=[{**job,'name':job['name']+'_h'+str(h),'mode':'oracle','head':h} for job in oldbatch['tiny'] for h in range(4)];assert batch=={**oldbatch,'tiny':tiny}
    assert pre['gate_passed'] and [p['name'] for p in pre['records']]==['zero','spin','php','batch'] and all(p['gate_passed'] for p in pre['records']);tiny_sats=tiny_unsats=0;checks=[];batch_events=[];batch_result=None
    for item in pre['records']:
        events,result=receipt_check(item,s)
        if item['name'] in ('spin','php'):
            assert item['status']=='UNKNOWN_TIMEOUT' and item['requested_seconds']==1 and item['killed'] and item['reaped']
            if item['name']=='php':assert any(e['event']=='SOLVE_ENTER' and e.get('assumption')==871 for e in events)
        elif item['name']=='batch':
            batch_events=events;batch_result=result;assert item['requested_seconds']==30 and result['status']=='BATCH_COMPLETE' and len(result['booleans'])==64 and len(result['cards'])==128 and len(result['tiny'])==128
            for C,answer in zip(batch['booleans'],result['booleans']):
                assert answer['sat']==boolean_oracle(C)
                if answer['sat']:assert all(any(answer['assignment'][abs(x)-1]==(x>0) for x in row) for row in C)
            assert all(answer==(sum(f['bits'][abs(x)-1]==(x>0) for x in f['lits'])<=f['bound']) for f,answer in zip(batch['cards'],result['cards']))
            for job,answer in zip(tiny,result['tiny']):
                meta=assumption_stage(job,answer,events);exists=fixed_exists(job['rows'],4,job['cap'],job['head']);assert (answer['status']=='SAT')==exists
                if exists:
                    tiny_sats+=1;check=cnf_check(job,answer);checks.append(check)
                else:tiny_unsats+=1;check=fingerprint(job);checks.append({'fixed_head_oracle_unsat':True});assert answer['status']=='UNSAT_UNVERIFIED'
                assert all(check[k]==answer[k]==meta[k] for k in FIELDS)
            assert item['independent_batch_checks']==checks
    assert [rec['name'] for rec in r['records']]==[v['name'] for v in s['views']] and r['unrun']==[];summary=[];knownclauses=knowncards=keys=0
    for view,rec in zip(s['views'],r['records']):
        assert rec['requested_seconds']==30;events,result=receipt_check(rec,s);name=rec['name'];job=json.loads((P/s['jobs'][name]['path']).read_text());meta=assumption_stage(job,result,events);truth=cnf_check(job,s['truekeys'][name]);assert all(meta[k]==truth[k] for k in FIELDS);knownclauses+=truth['clauses'];knowncards+=truth['atmost_constraints'];old_events=[json.loads(x) for x in (prior/(view['source_name']+'.stdout')).read_text().splitlines()];old_meta=next(e for e in old_events if e['event']=='FORMULA_DONE');assert all(meta[k]==old_meta[k] for k in FIELDS)
        old_rec=next(x for x in oldreport['records'] if x['name']==view['source_name']);assert old_rec['requested_seconds']==120 and old_rec['status']=='UNKNOWN_TIMEOUT'
        detail={'name':name,'process_status':rec['status'],'elapsed':rec['elapsed'],'requested_seconds':30,'returncode':rec['returncode'],'reaped':rec['reaped'],'supplied_head':job['head'],'assumption':meta['assumption'],'base_formula_identical_to_N192':True,'last_stage':events[-1]['event'],'stats':'UNAVAILABLE' if result is None else result.get('stats')}
        if result is not None and result['status']=='SAT':
            keys+=1;check=cnf_check(job,result);assert all(check[k]==result[k] for k in FIELDS) and rec['independent_key_check']==check;detail['normalized_key_sha256']=check['normalized_key_sha256'];detail['matches_supplied_u_G_A']=all(result[k]==s['truekeys'][name][k] for k in ('u','G','A'));fullrows=view['rows'];G=result['G'];A=set(result['A']);supported=0
            for raw in fullrows:
                state=list(range(83))
                for t,x in enumerate(tokens(raw,result['u'],83)):
                    if t>=2*len(raw)//3-1:supported+=state[x] in A
                    state=[G[state[x]] for x in range(83)]
            detail['frozen_key_suffix_membership']=supported
        else:assert 'independent_key_check' not in rec
        summary.append(detail);print('Audited paired oracle',name,rec['status'],flush=True)
    assert all(not (P/(name+'.stdout')).exists() for name in ('actual','joint0','joint1','global'))
    damages=0;firstjob=tiny[0];firstanswer=batch_result['tiny'][0]
    for mutation in ('head','literal','missing_stage'):
        events=copy.deepcopy(batch_events)
        target=next(e for e in events if e['event']=='SOLVE_ENTER' and e['name']==firstjob['name'])
        if mutation=='head':target['assumed_head']=(target['assumed_head']+1)%4
        elif mutation=='literal':target['assumption']+=1
        else:events.remove(target)
        try:assumption_stage(firstjob,firstanswer,events)
        except AssertionError:damages+=1
        else:raise AssertionError('BAD_ASSUMPTION_OR_STAGE_ACCEPTED')
    bad=copy.deepcopy(pre['records'][1]);bad['reaped']=False
    try:receipt_check(bad,s)
    except AssertionError:damages+=1
    else:raise AssertionError('BAD_REAP_ACCEPTED')
    out={'status':'PASS_N194_TRUE_HEAD_PLAIN_DIAGNOSTIC','runtime_gate_passed':True,'oracle_only':True,'summary':summary,'returned_oracle_keys':keys,'native_boolean_cases':64,'native_signed_card_cases':128,'fixed_head_tiny_cases':128,'tiny_sat':tiny_sats,'tiny_unsat_exhaustive_oracle':tiny_unsats,'paired_source_body_cells_checked':physical,'known_source_clauses_checked':knownclauses,'known_source_atmost_checked':knowncards,'actual_control_fits':0,'damage_cases':damages,'report_sha256':sha(P/'report.json'),'checker_sha256':sha(P/'check.py'),'helper_sha256':sha(P/'audit_reference.py'),'scope':'POST-EXPOSURE supplied-head oracle diagnostic on reused N192 views. No joint unknown-head recovery, prior-gate repair, actual fit, exclusion, historical key/language/meaning/solution.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out),flush=True)
if __name__=='__main__':main()
