"""Correct a report-only copied native-wall value; no experiment rerun."""
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
fit=json.loads((HERE/'results/actual/result.json').read_text())['fit']
assert fit['wall_seconds']==30.175689900000002
report=HERE/'RESULTS.md';old_report=report.read_bytes()
assert old_report.count(b'30.175747')==2
new_report=old_report.replace(b'30.175747',b'30.175690')
new_report+=b'\nReport correction: the initial summary copied native wall time as30.175747;\nthe saved result is30.175689900000002, rounded30.175690. Raw result/audit\nremain unchanged. This does not affect status, budgets, work or conclusions.\n'
ledger=ROOT/'ledger.csv';old=ledger.read_bytes();assert old.count(b'30.175747native')==1
new=old.replace(b'30.175747native',b'30.175690native')
assert new.split(b'N82,')[0]==old.split(b'N82,')[0]
manifest=ROOT/'SHA256SUMS.txt';prior=manifest.read_bytes()
before=hashlib.sha256(old).hexdigest().encode()+b'  ledger.csv';assert prior.count(before)==1
after=hashlib.sha256(new).hexdigest().encode()+b'  ledger.csv'
record={'scope':'Report/ledger copied wall-time erratum only; no fit/key/source/native result changed',
        'reported_before':30.175747,'actual_native_wall':fit['wall_seconds'],'rounded_after':30.175690,
        'old_report_sha256':hashlib.sha256(old_report).hexdigest(),'new_report_sha256':hashlib.sha256(new_report).hexdigest(),
        'old_ledger_sha256':hashlib.sha256(old).hexdigest(),'new_ledger_sha256':hashlib.sha256(new).hexdigest(),
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
with (HERE/'results/report_erratum.json').open('x',encoding='utf-8') as f:json.dump(record,f,indent=2)
report.write_bytes(new_report);ledger.write_bytes(new);manifest.write_bytes(prior.replace(before,after))
assert manifest.read_bytes().replace(after,before)==prior
print('Corrected copied native-wall summary to30.175690; native artifacts unchanged.')
