import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_N190_PRESERVED_RUNTIME_FAILURE_AUDIT' and a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check_failure.py') and a['native_cipher_solve_calls']==a['actual_control_fits']==a['full_source_fits']==0
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N189'
scope='RUNTIMEgateFAIL/PREcipher PythonTypeError event(name,**kw) name-metadata collision; NOTnativecipherfailure. ZeroNOlaunch/spin1skilledreaped1.02355s;PHP+batchexit1BEFOREnativecipherSOLVE_ENTER. Batch64Boolean nativecallsreached/NOresultfile=>ZEROacceptedverifiedBooleanoutcomes. Parentexit0recordsfailedgate;ALL4fresh190source+4actual-controlworkersUNRUN/nativeciphercalls0. Originalprotocol-code-inputs-logs-preserved/NOretry-or-rewrite. Independent2054sourcephysicalcells/RNG/prefix-onlypayload/hashes/deadline-kill-reap/2processdamagesPASS/checkerexit0. N189enginebytecopy/modelunchanged/full1036/679bodyprefix+9IV/348suffixnotfit/t=fullpos-1/preexposed/no key-language-meaning-feasibility-exclusion-solution. AuditSHA256'+sha(P/'audit.json')+'.'
row=['N190','Joint membership native runtime blocked by pre-cipher logging collision','OBSERVED',scope,'experiments/iv_membership_sat/RESULTS.md','Separate logging-only corrected invocation with exact worker diff, fresh calibration and unchanged process/encoder/budget; preserve original failure, no native admission from intermediate markers or no-source-run as model exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered preserved N190 runtime logging failure; full source/target fits UNRUN.')
