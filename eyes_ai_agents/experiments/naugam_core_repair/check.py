import collections,json,time
from pathlib import Path
from bare_core import HERE,ROOT,sha,decode_model
from bare_oracle import literal_decode,physical_model,scan_cnf
from engine import save
PREV=HERE.parent/'naugam_frequency_tempering'

def main():
    begin=time.perf_counter();pre=json.loads((HERE/'preflight.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes())
    assert pre['status']=='PASS'and r['preflight_sha256']==sha(HERE/'preflight.json')and not r['actual_run']
    for name,h in pre['hashes'].items():assert sha(ROOT/name)==h,name
    for t in pre['tiny']:assert t['minimum_distance']==t['returned_distance']
    outcomes=[];totalcores=0
    for i,entry in enumerate(r['outcomes']):
        assert entry['exitcode']==0 and not entry['outer_guard']and entry['log_sha256']==sha(HERE/f'control{i}.log')
        z=json.loads((HERE/f'control{i}_schema.json').read_bytes());src=json.loads((PREV/f'source{i}.json').read_bytes());old=json.loads((PREV/f'control{i}.json').read_bytes())
        assert z['rows']==src['rows']and z['predicted']==old['selected']['key']and z['parameter']==[83,33,8,41]
        virtual=[]
        for row in src['rows']:
            deck=z['predicted'][:];word=[]
            for code in row:
                h=deck.index(code);word.append(h);j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
            virtual.append(word)
        assert virtual==old['heads']
        initial_head_matches=sum(x==y for a,b in zip(virtual,src['words'])for x,y in zip(a,b))
        assert len(z['guards'])==83 and z['guards']==list(range(z['physical_variables']+1,z['variables']+1))
        expected=[[-g,v if code>>bit&1 else-v]for g,bits,code in zip(z['guards'],z['root'],z['predicted'])for bit,v in enumerate(bits)]
        with(HERE/f'control{i}.cnf').open()as stream:tail=list(collections.deque(stream,maxlen=len(expected)))
        assert [list(map(int,line.split()))for line in tail]==[clause+[0]for clause in expected]
        assert z['clauses']-z['physical_clauses']==len(expected)==581
        known=(HERE/f'control{i}_known.bin').read_bytes();known_physical=physical_model(z,known)
        assert known_physical['key']==src['key']and known_physical['inputs']==src['words']
        assert all(bool(known[g])==(src['key'][q]==z['predicted'][q])for q,g in enumerate(z['guards']))
        scan_cnf(HERE/f'control{i}.cnf',known)
        path=HERE/f'fit{i}'/'native.json';assert entry['native_sha256']==sha(path);out=json.loads(path.read_bytes());assert out['threads']==16
        lookup={g:q for q,g in enumerate(z['guards'])};cores=[];native_seconds=0;master_seconds=0;native_calls=0;previous_time=0
        for iteration,record in enumerate(out['history']):
            assert record['iteration']==iteration and record['elapsed']>=previous_time;previous_time=record['elapsed'];master=record['master'];master_seconds+=master['wall_time']
            if master['status']in ['UNKNOWN','MODEL_INVALID','INFEASIBLE']:
                assert iteration==len(out['history'])-1 and out['status']=='UNKNOWN_MASTER';continue
            assert master['status']in ['TRIVIAL_OPTIMAL','OPTIMAL','FEASIBLE']
            released=master['released'];assert len(set(released))==len(released)and all(0<=q<83 for q in released)
            assert round(master['objective'])==len(released)and all(set(released)&set(c)for c in cores)
            if master['status']=='TRIVIAL_OPTIMAL':assert not cores and released==[]
            else:
                assert master['branches']>=0 and master['conflicts']>=0 and 'CpSolverResponse summary' in master['response']
            if 'native_status'not in record:
                assert out['status']=='TIME_GUARD'and iteration==len(out['history'])-1;continue
            expected_assumptions=[g for q,g in enumerate(z['guards'])if q not in released]
            assert record['assumptions']==expected_assumptions;native_seconds+=record['native_seconds'];native_calls+=1
            if record['native_status']=='UNSAT':
                raw=record['raw_core'];assert raw and all(-v in expected_assumptions for v in raw)
                core=sorted({lookup[-v]for v in raw});assert core==record['core']and not set(core)&set(released)and core not in cores
                # Retention of the planted solution is necessary, not independent
                # verification of every full native UNSAT/core claim.
                assert any(src['key'][q]!=z['predicted'][q]for q in core);cores.append(core)
            else:assert iteration==len(out['history'])-1 and record['native_status']in ['SAT','UNKNOWN']
        assert cores==out['cores'];totalcores+=len(cores)
        answer=None
        if out['model_found']:
            model=(HERE/f'fit{i}'/'model.bin').read_bytes();scan_cnf(HERE/f'control{i}.cnf',model);answer=physical_model(z,model)
            assert out['status']=='SAT'and all(model[g]for g in out['history'][-1]['assumptions'])
            assert literal_decode(src['rows'],answer['key'],z['parameter'])==answer['inputs']
        else:assert out['status']in ['UNKNOWN_NATIVE','UNKNOWN_MASTER','TIME_GUARD','ITERATION_CAP']
        master_log=HERE/f'fit{i}'/'master.log';log=master_log.read_text();search_starts=log.count('Starting search at')
        outcomes.append(dict(case=i,status=out['status'],cores=len(cores),native_calls=native_calls,last_released=len(out['history'][-1]['master'].get('released',[])),
                             initial_input_matches_posthoc=initial_head_matches,
                             last_master_status=out['history'][-1]['master']['status'],master_seconds=master_seconds,native_seconds=native_seconds,
                             search_seconds=out['search_seconds'],load_seconds=out['load_seconds'],master_search_starts=search_starts,
                             exact_key=answer is not None and answer['key']==src['key'],exact_inputs=answer is not None and answer['inputs']==src['words'],
                             master_log_sha256=sha(master_log),native_sha256=sha(path)))
    save(HERE/'audit.json',dict(status='PASS',outcomes=outcomes,total_cores=totalcores,full_core_proofs_independently_checked=False,
         result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'),seconds=time.perf_counter()-begin))
    print('AUDIT PASS',totalcores,'cores',round(time.perf_counter()-begin,2),'seconds')
if __name__=='__main__':main()
