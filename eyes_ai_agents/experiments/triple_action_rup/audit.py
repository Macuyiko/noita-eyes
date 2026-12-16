"""Cross-check the new unit propagator and bind all nine checked certificates."""
import hashlib
import itertools
import json
from pathlib import Path
import checker

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
PREVIOUS=ROOT/'experiments/triple_action_cnf'


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def naive_rup(formula,clause):
    true=set()
    for lit in clause:
        if lit in true: return True
        true.add(-lit)
    changed=True
    while changed:
        changed=False
        for row in formula:
            if any(lit in true for lit in row): continue
            free=[lit for lit in row if -lit not in true]
            if not free: return True
            if len(free)==1:
                true.add(free[0]); changed=True
    return False


def local_oracles():
    count=0
    for n in range(1,4):
        rows=[]
        for length in (1,2):
            for variables in itertools.combinations(range(1,n+1),length):
                for signs in itertools.product((-1,1),repeat=length): rows.append([a*b for a,b in zip(variables,signs)])
        queries=[]
        for marks in itertools.product((-1,0,1),repeat=n): queries.append([i*mark for i,mark in enumerate(marks,1) if mark])
        for size in range(4):
            for chosen in itertools.combinations(rows,size):
                for clause in queries:
                    expected=naive_rup(chosen,clause)
                    out=checker.verify(n,chosen,[' '.join(map(str,clause+ [0]))])
                    # Failure at line1 is a rejected RUP inference; line-1 means
                    # valid inference but no complete contradiction yet.
                    approved=out['error_line']!=1
                    assert approved==expected,(n,chosen,clause,out,expected)
                    count+=1
    return count


def main():
    result=json.loads((HERE/'result.json').read_text()); assert result['status']=='ALL_NINE_CHECKED'
    for path,digest in result['hashes'].items(): assert sha(ROOT/path)==digest
    for path,digest in result['jit_cache_hashes'].items(): assert sha(HERE/path)==digest
    local=local_oracles()
    calibration=json.loads((HERE/'calibration.json').read_text()); assert len(calibration)==256
    for c in calibration:
        n=c['variables']; truth=any(all(any(bool(bits>>(abs(l)-1)&1)==(l>0) for l in row) for row in c['clauses']) for bits in range(1<<n))
        assert truth==c['satisfiable']
        assert c['compiled']['status']==('INVALID_OR_INCOMPLETE_PROOF' if truth else 'CHECKED_RUP_UNSAT')
    old=json.loads((PREVIOUS/'result.json').read_text()); semantic=json.loads((PREVIOUS/'audit.json').read_text())
    assert old['complete'] and semantic['status']=='PASS' and semantic['result_sha256']==sha(PREVIOUS/'result.json')
    assert semantic['counter_truth_assignments']==43690 and sum(semantic['tiny_independent_oracles'].values())==320
    assert len(semantic['supplied_full_sources'])==2 and all(p['cells']==1036 for p in semantic['supplied_full_sources'])
    assert semantic['cnf_regenerator_sha256']==sha(PREVIOUS/'proof_audit.py')
    previous_checker=json.loads((PREVIOUS/'proof_audit.json').read_text()); cross=0; total_lines=0
    assert len(result['cases'])==9 and [r['index'] for r in result['cases']]==list(range(9))
    for r in result['cases']:
        native=old['phases'][0]['terminal'][str(r['index'])]
        assert native['last']==old['phases'][0]['cases'][r['index']]
        assert r['cnf_sha256']==native['cnf_sha256'] and r['proof_sha256']==native['proof_sha256']
        assert r['verification']['status']=='CHECKED_RUP_UNSAT' and r['verification']['proof_lines']==native['proof_lines']
        assert r['verification']['error_line']==0 and r['seconds']<300
        assert sha(PREVIOUS/f"actual_{r['index']:03}.drup.gz")==r['proof_sha256']
        prior=previous_checker['cases'][r['index']]
        if prior['verification']['status']=='CHECKED_RUP_UNSAT':
            assert prior['cnf_sha256']==r['cnf_sha256']; cross+=1
        total_lines+=native['proof_lines']
    canonical=ROOT/'experiments/canonical_triple_action/table_audit.json'
    coverage=json.loads(canonical.read_text()); assert coverage['status']=='PASS' and coverage['actual_selected_actions']==9
    assert coverage['table_sha256']==sha(ROOT/'experiments/canonical_triple_action/canonical_tables.json')
    cycles=json.loads((ROOT/'experiments/moving_triple_cycle_types/audit.json').read_text())
    assert cycles['status']=='PASS' and cycles['actual_stutter_types']==[[1,1,1,1,1,1,3],[1,1,1,1,1,4]]
    out={'status':'PASS','actual_verdict':'CERTIFIED_CONDITIONAL_TRIPLE_GEOMETRY_EXCLUSION','proofs_checked':9,
         'proof_lines':total_lines,'old_independent_checker_agreements':cross,'independent_local_rup_oracles':local,
         'random_semantic_oracles':256,'canonical_action_cases':9,'supplied_full_positive_cells':2072,
         'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__)),
         'semantic_audit_sha256':sha(PREVIOUS/'audit.json'),'canonical_coverage_sha256':sha(canonical)}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__=='__main__': main()
