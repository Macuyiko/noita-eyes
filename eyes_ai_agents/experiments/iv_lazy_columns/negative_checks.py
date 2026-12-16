"""Post-audit negative job/trace receipts; no native execution."""
import copy,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent_n205_check',P/'check.py');audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
src=audit.read(P/'inputs.json');report=audit.read(P/'report.json');receipt=audit.read(P/'audit.json');assert receipt['report_sha256']==audit.sha(P/'report.json') and receipt['checker_sha256']==audit.sha(P/'check.py');rec=report['records'][0]
bad=dict(rec);bad['stdout_sha256']='0'*64
try:audit.process_check(bad,src)
except AssertionError:pass
else:raise AssertionError('wrong trace hash accepted')
badsrc=copy.deepcopy(src);badsrc['jobs'][rec['name']]['sha256']='0'*64
try:audit.process_check(rec,badsrc)
except AssertionError:pass
else:raise AssertionError('wrong job identity accepted')
out=dict(status='PASS_WHOLE_COLUMN_JOB_TRACE_NEGATIVES',trace_hash_rejections=1,job_identity_rejections=1,report_sha256=audit.sha(P/'report.json'),audit_sha256=audit.sha(P/'audit.json'),checker_sha256=audit.sha(P/'check.py'),script_sha256=audit.sha(Path(__file__)),scope='Metadata tamper checks only; no solver rerun or file changes.')
(P/'negative_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
