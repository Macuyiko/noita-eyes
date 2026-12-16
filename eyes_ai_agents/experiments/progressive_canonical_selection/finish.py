import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
pairs=[]
for j in range(4):
    path=P/(str(j)+'_audit.json')
    if not path.exists():break
    a=json.loads(path.read_text());assert a['pair_index']==j and a['checker_sha256']==sha(P/'check.py') and a['engine_sha256']==sha(P/'engine.py') and a['worker_sha256']==sha(P/'worker.py') and a['sources_sha256']==sha(P/'sources.json') and a['dual_certificates_sha256']==sha(P/(str(j)+'_dual_certificates.json')) and a['damage_cases']==3
    pairs.append(a)
    if not a['Fourier_pair_gate']:break
assert pairs and (len(pairs)==4 or not pairs[-1]['Fourier_pair_gate'])
for j in range(len(pairs),4):
    for kind in ('original','conjugate'):assert not (P/(str(j)+'_'+kind+'_fit.json')).exists()
out={'status':'ALL_SUPPLIED_PHASE_COMPONENT_GATES_PASS' if all(a['Fourier_pair_gate'] for a in pairs) else 'STOPPED_AT_FAILED_SUPPLIED_PHASE_PAIR','completed_pairs':len(pairs),'Fourier_pair_gates':[a['Fourier_pair_gate'] for a in pairs],'summaries':[dict(s,pair_index=a['pair_index']) for a in pairs for s in a['summaries']],'ORACLE_beta_supplied':True,'actual_fits':0,'remaining_workers_unrun':2*(4-len(pairs)),'last_assignment_duals':sum(a['last_assignment_duals'] for a in pairs),'dual_inequalities':sum(a['dual_inequalities'] for a in pairs),'native_assignments':sum(a['native_assignments'] for a in pairs),'pair_audit_sha256':[sha(P/(str(j)+'_audit.json')) for j in range(len(pairs))],'sources_sha256':sha(P/'sources.json'),'engine_sha256':sha(P/'engine.py'),'checker_sha256':sha(P/'check.py'),'finish_sha256':sha(Path(__file__)),'scope':'Finite supplied-phase component gate; passed and failed pairs both retained, no blind full-key recovery, actual evidence, population success-rate estimate or cipher exclusion.'};(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='summaries'}))
