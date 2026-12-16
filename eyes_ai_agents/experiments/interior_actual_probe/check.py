"""N82 source/input/control/process audit. Native UNSAT remains UNVERIFIED."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
ALIGN=[[2,39,2,74,32],[6,57,8,58,33],[6,68,7,71,34]]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    out=HERE/'results';index=json.loads((out/'index.json').read_text());binding=json.loads((out/'bindings.json').read_text())
    assert sha(out/'bindings.json')==index['bindings_sha256']
    for p,h in binding['current'].items():assert sha(HERE/p)==h
    for p,h in binding['prior'].items():assert sha(ROOT/p)==h
    prep=json.loads((out/'preparation.json').read_text());prepared=json.loads((out/'preparation_audit.json').read_text())
    assert sha(out/'preparation.json')==binding['preparation_sha256']==prepared['preparation_sha256']
    assert sha(out/'preparation_audit.json')==binding['preparation_audit_sha256'] and prepared['status']=='PASS'
    raw=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sha(ROOT/'data/corpus.json')==prep['corpus_sha256']
    assert list(map(len,raw.values()))==[99,103,118,102,137,124,119,120,114] and sum(map(len,raw.values()))==1036
    r=json.loads((out/'actual/result.json').read_text());assert sha(out/'actual/result.json')==index['target_result_sha256']
    for p,h in r['hashes'].items():assert sha(out/'actual'/p)==h
    data=json.loads((out/'actual/input.json').read_text())
    assert data=={'rows':[row[:-10] for row in raw.values()],'n':83,'cap':26,'seed':prep['fit_seed'],
                  'wall':1200,'deterministic':1000,'workers':4,'alignments':ALIGN}
    assert sum(map(len,data['rows']))==946
    fit=r['fit'];assert fit and fit==json.loads((out/'actual/stdout.txt').read_text())
    assert fit['input_sha256']==sha(out/'actual/input.json') and fit['ortools_version']=='9.15.6755'
    assert (fit['workers'],fit['wall_limit'],fit['deterministic_limit'])==(4,1200,1000)
    assert fit['model_counts']['selector_equalities']==99 and fit['seed']==prep['fit_seed']
    assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['parent_deadline']==1320
    stages=[json.loads(line)['stage'] for line in (out/'actual/events.jsonl').read_text().splitlines()]
    assert stages==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT','SERIALIZE']
    assert r['negative_claim'] is False and r['capability_validated'] is False
    assert index['actual_fits']==1 and index['capability_validated'] is False and index['solution_claim'] is False
    assert fit['status']=='INFEASIBLE' and fit['key'] is None
    assert index['target_lead'] is False and index['control_fits']==0 and r['evaluation']=={'lead':False,'reason':'NO_CANDIDATE'}
    # A no-candidate result has no physical/meaning proof and no exclusion.
    report={'status':'PASS','result_scope':'UNVERIFIED_NATIVE_INFEASIBLE','actual_fits':1,'control_fits':0,
            'prepared_controls':16,'candidate':None,'exclusion_claim':False,'solution_claim':False,
            'source_input_mask_process_hash_audit':True,'independent_UNSAT_proof':False,
            'checker_sha256':sha(__file__),'index_sha256':sha(out/'index.json'),'result_sha256':sha(out/'actual/result.json'),
            'limits':'Same-agent artifact audit, not native-branch replay, full-model independent encoding or an UNSAT certificate.'}
    with (out/'audit.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
