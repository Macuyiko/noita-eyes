"""Post-audit exact transport check for fixed tables and matching certificates."""
import importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent_n202_check',P/'check.py');check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)
r=check.read(P/'report.json');audit=check.read(P/'audit.json');assert audit['report_sha256']==check.sha(P/'report.json') and audit['checker_sha256']==check.sha(P/'check.py');bank=check.read(P.parent/'iv_path_geometry/inputs.json');prior=check.read(P.parent/'iv_interval_flow/report.json');count=0
for i in range(4):
    d=bank['datasets'][3*i];global_d=bank['datasets'][3*i+1];pi=bank['sources'][i]['pi'];labels=[x for x in range(83) if x!=d['head']];idx={x:j for j,x in enumerate(labels)};global_labels=[x for x in range(83) if x!=global_d['head']];gi={x:j for j,x in enumerate(global_labels)};transport={j:gi[pi[x]] for j,x in enumerate(labels)};rank={x:j for j,x in enumerate(d['order'])};ss=[check.cell.normalize(row[:2*len(row)//3],d['head']) for row in d['rows']];T=max(map(len,ss));obs=[0]*82
    for s in ss:
        for t,x in enumerate(s):obs[idx[x]]|=1<<t
    original=r['profiles'][3*i]['cases'];glob=r['profiles'][3*i+1]['cases'];assert len(original)==len(glob)
    for a,b in zip(original,glob):
        assert a['depth']==b['depth'] and (None if a['edge'] is None else [pi[x] for x in a['edge']])==b['edge'];p=[None]*82
        for x in d['order'][:a['depth']]:p[idx[x]]=idx[d['G'][x]]
        if a['edge'] is not None:p[idx[a['edge'][0]]]=idx[a['edge'][1]]
        cert=prior['profiles'][3*i]['cases'][a['prior_case']]['result'];rows=check.reconstruct(p,obs,T,labels,rank,cert);assert check.digest(rows)==a['membership_sha256'];moved=[sum((row>>j&1)<<transport[j] for j in range(82)) for row in rows];assert check.digest(moved)==b['membership_sha256'];ma=a['matching'];mb=b['matching'];assert ma['status']==mb['status']
        if ma['status']=='FIXED_TABLE_HALL_SHORTAGE':assert ma['signature']==mb['signature'] and [transport[x] for x in ma['tails']]==mb['tails'] and [transport[x] for x in ma['heads']]==mb['heads']
        else:
            assert all(mb['G'][transport[x]]==transport[ma['G'][x]] for x in range(82));assert [pi[x] for x in a['key_A']]==[x for x in sorted(b['key_A'],key=lambda x:pi.index(x))] and all(b['key_G'][pi[x]]==(None if y is None else pi[y]) for x,y in enumerate(a['key_G']))
        count+=1
out=dict(status='PASS_FIXED_TABLE_AND_CERTIFICATE_GLOBAL_TRANSPORT',paired_tables=count,report_sha256=check.sha(P/'report.json'),audit_sha256=check.sha(P/'audit.json'),checker_sha256=check.sha(P/'check.py'),script_sha256=check.sha(Path(__file__)),scope='Dependent relabeling invariance only, not independent recovery samples.')
(P/'covariance.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
