"""Post-fit score comparison only; no search or changes to frozen candidates."""
import importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent_n199_check',P/'check.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
r=audit.read(P/'report.json');inputs=audit.read(P/'inputs.json');receipt=audit.read(P/'audit.json');assert receipt['report_sha256']==audit.sha(P/'report.json')
records=[]
for d,f in zip(inputs['datasets'],r['fits']):
    if d['name'].startswith('control'):continue
    src=inputs['sources'][0 if d['name'] in ('source199001','global199101') else 1];G=src['G']
    if d['name'].startswith('global'):
        G=[None]*83
        for x,y in enumerate(src['G']):
            if y is not None:G[src['pi'][x]]=src['pi'][y]
    u=d['head'];labels=[x for x in range(83) if x!=u];ss=[audit.normalize(row[:2*len(row)//3],u) for row in d['rows']];C,scale=audit.matrices(ss,labels);q=[labels.index(G[x]) for x in labels];truth=audit.score_batch(C,audit.np.array([q]))[0];res=f['result'];selected=res['states'][res['selected']]
    records.append(dict(name=d['name'],scale=scale,true_score=truth,initial_score=res['states'][0]['score'],selected_score=selected['score'],final_score=res['states'][-1]['score'],truth_above_every_visited=truth>max(s['score'] for s in res['states']),true_prefix_support=len(audit.support(ss,G))))
out=dict(status='POSTFIT_SUPPLIED_TRUTH_SCORE_DIAGNOSTIC_ONLY',records=records,report_sha256=audit.sha(P/'report.json'),audit_sha256=audit.sha(P/'audit.json'),checker_sha256=audit.sha(P/'check.py'),diagnostic_sha256=audit.sha(Path(__file__)),scope='No refit, gate rescue or global optimality claim; true G evaluated after candidate freeze.')
(P/'truth_diagnostic.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
