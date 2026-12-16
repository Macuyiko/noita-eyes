"""Post-run descriptive cut inventory; no model changes or new native calls."""
import hashlib,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent_n205_check',P/'check.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
r=audit.read(P/'report.json');receipt=audit.read(P/'audit.json');assert receipt['report_sha256']==audit.sha(P/'report.json');records=[]
for rec in r['records']:
    seen=set();degree=set();other=0;info={}
    for e in audit.stream(P/rec['stdout'],info):
        if e['event']!='HALL_CUT':continue
        key=(e['u'],tuple(e['S']),tuple(e['N']));assert key not in seen;seen.add(key)
        if len(e['S'])==1 and not e['N']:degree.add((e['u'],e['S'][0]))
        else:other+=1
    records.append(dict(name=rec['name'],distinct_cuts=len(seen),singleton_zero_neighbor_cuts=len(degree),other_hall_cuts=other,possible_guarded_row_existence_conditions=83*82,partial_final_bytes=info['partial_bytes']))
out=dict(status='PASS_POSTRUN_NO_DUPLICATE_HALL_CUTS',records=records,report_sha256=audit.sha(P/'report.json'),audit_sha256=audit.sha(P/'audit.json'),checker_sha256=audit.sha(P/'check.py'),script_sha256=audit.sha(Path(__file__)),scope='Descriptive recorded-cut inventory only. Singleton zero-neighbor Hall clauses express necessary row nonemptiness; no new fit, performance proof or model exclusion.')
(P/'cut_profile.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
