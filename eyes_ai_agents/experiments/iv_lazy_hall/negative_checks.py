"""Additional post-audit job/trace tamper rejection; no new solver calls."""
import copy,importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('independent_n203_check',P/'check.py');check=importlib.util.module_from_spec(spec);spec.loader.exec_module(check)
src=check.read(P/'inputs.json');report=check.read(P/'report.json');audit=check.read(P/'audit.json');assert audit['report_sha256']==check.sha(P/'report.json') and audit['checker_sha256']==check.sha(P/'check.py');record=report['records'][0]
bad_record=dict(record);bad_record['stdout_sha256']='0'*64
try:check.process_check(bad_record,src)
except AssertionError:pass
else:raise AssertionError('damaged trace receipt admitted')
bad_inputs=copy.deepcopy(src);bad_inputs['jobs'][record['name']]['sha256']='0'*64
try:check.process_check(record,bad_inputs)
except AssertionError:pass
else:raise AssertionError('wrong job identity admitted')
out=dict(status='PASS_ADDITIONAL_JOB_TRACE_NEGATIVES',trace_receipt_rejections=1,job_identity_rejections=1,report_sha256=check.sha(P/'report.json'),audit_sha256=check.sha(P/'audit.json'),checker_sha256=check.sha(P/'check.py'),script_sha256=check.sha(Path(__file__)),scope='Actual verifier failures on modified metadata, no solver re-execution or file tampering.')
(P/'negative_audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
