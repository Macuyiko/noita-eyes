"""Post-profile supplied-key counterexample: fixed-table failure is not key exclusion."""
import importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent_n202_check',P/'check.py');check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)
r=check.read(P/'report.json');bank=check.read(P.parent/'iv_path_geometry/inputs.json');d=bank['datasets'][0];src=bank['sources'][0];case=r['profiles'][0]['cases'][0];assert case['depth']==0 and case['edge'] is None and case['matching']['status']=='FIXED_TABLE_HALL_SHORTAGE'
labels=[x for x in range(83) if x!=d['head']];idx={x:i for i,x in enumerate(labels)};order=[idx[x] for x in d['order']];rank={x:i for i,x in enumerate(d['order'])};streams=[check.cell.normalize(row[:2*len(row)//3],d['head']) for row in d['rows']];T=max(map(len,streams));obs=[0]*82
for ss in streams:
    for t,x in enumerate(ss):obs[idx[x]]|=1<<t
p=[None]*82;prior=check.read(P.parent/'iv_interval_flow/report.json');certificate=prior['profiles'][0]['cases'][case['prior_case']]['result'];fixed=check.reconstruct(p,obs,T,labels,rank,certificate);assert check.digest(fixed)==case['membership_sha256'];assert check.validate_matching(fixed,p,order,case['matching'])=='HALL'
G=d['G'];A=src['A'];truth=[]
for t in range(T):
    row=0
    for j,x in enumerate(labels):
        for _ in range(t):x=G[x]
        if x in A:row|=1<<j
    truth.append(row)
assert truth!=fixed and len({row.bit_count() for row in truth})==1 and truth[0].bit_count()==30
assert all(truth[t]>>x&1 for x,mask in enumerate(obs) for t in range(T) if mask>>t&1)
assert all((truth[t+1]>>j&1)==(truth[t]>>idx[G[x]]&1) for t in range(T-1) for j,x in enumerate(labels))
prefix,suffix=check.physical_replay(d['rows'],d['head'],G,A);assert prefix==679 and suffix==[348,348]
out=dict(status='VERIFIED_FIXED_TABLE_FAILURE_NOT_PARTIAL_KEY_EXCLUSION',dataset=d['name'],partial_edges=0,fixed_membership_sha256=check.digest(fixed),alternative_membership_sha256=check.digest(truth),supplied_alternative_key_sha256=check.digest([d['head'],G,A]),alternative_row_count=30,prefix_body_replayed=prefix,suffix=suffix,report_sha256=check.sha(P/'report.json'),checker_sha256=check.sha(P/'check.py'),script_sha256=check.sha(Path(__file__)),scope='Synthetic supplied key; fixed-table Hall failure coexists with valid alternative M for the SAME empty partial G and observations. No new fit or target claim.')
(P/'counterexample.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
