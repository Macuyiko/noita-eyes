"""Collect checked results after both solver runs and the independent clause audit."""
import json
import hashlib
import re
from pathlib import Path
from run import HERE, ROOT, PREV, BASE, sha, load

def save(folder, name, value):
    (folder/name).write_text(json.dumps(value,indent=2)+'\n')

def register_result(number, folder, title, finding, next_step):
    import sys
    sys.path.insert(0,str(ROOT/'experiments/suffix_ring_tempering'))
    from register import register
    register('N'+str(number-1), ['N'+str(number),title,'OBSERVED',finding+' AuditSHA256='+sha(folder/'audit.json'),folder.relative_to(ROOT).as_posix()+'/RESULTS.md',next_step],folder,'audit.json')

def main():
    cases=load(HERE/'result.json')
    prior=load(PREV/'final.json')['widths']
    counts=load(HERE/'clause_counts.json')
    assert [r['q'] for r in cases]==prior['41']
    assert set(counts)==set(map(str,prior['41']))
    body=(PREV/'base/payload').read_bytes()
    open41=[]
    for r in cases:
        q=r['q']
        assert counts[str(q)]==r['added_clauses']
        h=hashlib.sha256((HERE/f'q{q}.header').read_bytes())
        h.update(body)
        h.update((HERE/f'q{q}.units').read_bytes())
        assert h.hexdigest()==r['cnf_sha256']
        log=(HERE/f'q{q}.log').read_text()
        if r['verified']:
            assert r['rc']==20 and log.count('s VERIFIED')==2 and sha(HERE/f'q{q}.lrat')==r['proof_sha256']
        else:
            assert r['rc']==124 and 'solve_exit 124' in log
            open41.append(q)
    open40=[q for q in prior['40'] if q in open41 and q+1 in open41]
    cert=[r['q'] for r in cases if r['verified']]
    common=dict(corpus_sha256=sha(ROOT/'data/corpus.json'),coordinates='zero-based header-inclusive half-open; all nine full panels, 1036 exposed cells',fit='common arbitrary root, D=33, S=8 right, contiguous heads, encrypted first symbols, no plaintext ties')
    audit=dict(common,verified=cert,open41=open41,open40=open40,controls=load(HERE/'controls.json'),hashes={str(f.relative_to(ROOT)):sha(f) for f in [HERE/'result.json',HERE/'clause_counts.json',HERE/'check.py',HERE/'run.py',PREV/'final.json',BASE/'actual_schema.json']})
    save(HERE,'audit.json',audit)
    msg=f'Checked LRAT excludes {len(cert)} of 16 remaining second heads at width 41. Open second heads at width 41: {open41}; at width 40 after translations: {open40}.'
    (HERE/'RESULTS.md').write_text('# Tracing cards 66 and 5 at width 41\n\n'+msg+'\n\nAll nine full panels use an arbitrary common starting deck, ordinary encrypted headers, fixed D=33 and right S=8. Each message may have arbitrary inputs in the contiguous read window. All 1036 cells were previously exposed. There is no held-out prediction.\n\nTwo independent known-key plants of the same lengths validate the added clauses. An independent enumerator reconstructs the clauses from literal swap and rotation moves. Exact formula hashes, proof hashes, plant key hashes and coordinate conventions are in the result and audit files. The one-core solver had 240 seconds per case. Each certificate passed lrat-trim twice. A width-40 solution at q would embed in width 41 at both q and q+1. Widths up to 39 were previously excluded.\n')
    register_result(1014,HERE,'Two physically tracked cards on all remaining ordinary width41 branches',msg,'Proof status applies only to the fixed offsets and shared starting deck.')
    pf=ROOT/'experiments/naugam_painless_tracks'
    casesp=[]
    for q,ref in [(9,ROOT/'experiments/naugam_width39_roots/tracks/q9.json'),(0,HERE/'q0.json')]:
        raw=(pf/f'case{q}.log').read_bytes()
        log=raw.decode('utf-16' if raw[:2]==b'\xff\xfe' else 'utf-8-sig')
        expected=load(ref)['cnf_sha256']
        assert log.startswith(expected) and 's UNSATISFIABLE' in log and 'Producers: 4, Consumers: 4' in log
        workers=re.findall(r'\| K(\d)\s*\|\s*(\d+)\s*\|',log)
        assert len(workers)==4 and all(int(n)>0 for _,n in workers)
        casesp.append(dict(case=q,cnf_sha256=expected,conflicts=workers,seconds=float(re.search(r'Resolution time: ([\d.]+)',log)[1]),shared=int(re.search(r'sharedCls (\d+)',log)[1]),log_sha256=sha(pf/f'case{q}.log')))
    save(pf,'audit.json',dict(common,control_and_target=casesp,image='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06',args='-c=4 -solver=k -shr-strat=1 -gshr-strat=-1 -v=1 -t=90',independent_q0_verified=0 in cert))
    msgp='Four cooperating Kissat workers reproduced the certified width-39 root5=9 control in 15.33 s and returned native UNSAT for width-41 q=0 in 33.99 s. Both runs reached conflict search.'
    (pf/'RESULTS.md').write_text('# Painless on two fixed Naugam formulas\n\n'+msgp+' The width-41 run shared 35,750 clauses. The exact CNF hashes match the proof jobs. Independent width-41 q=0 LRAT result at the 240 second cap: '+('verified' if 0 in cert else 'timeout')+'.\n\nBoth full-corpus formulas were previously exposed. This is a throughput pilot with one known contradiction control and one target. The same four-worker portfolio and 90-second deadline applied to both. CPU allocation and proof-output requirements differ from the independent CaDiCaL run. No general speedup estimate or new checked proof follows from Painless alone. The local image digest, arguments, conflicts and log hashes are in audit.json.\n')
    register_result(1015,pf,'Four-worker Painless portfolio on fixed tracked-card CNFs',msgp,'Use native outcomes for prioritization and certified proofs for exclusions.')
    print(msg)
if __name__=='__main__': main()
