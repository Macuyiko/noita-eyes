import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_N191_JOINT_MEMBERSHIP_SAT_AUDIT' and a['runtime_gate_passed'] and not a['source_gate_passed'] and a['report_sha256']==sha(P/'report.json') and a['inputs_sha256']==sha(P/'inputs.json') and a['checker_sha256']==sha(P/'check.py') and a['known_source_clauses_checked']==10421132 and a['returned_full_keys']==a['actual_control_fits']==0 and a['damage_cases']==7
assert len(a['summary'])==4 and all(x['process_status']=='UNKNOWN_TIMEOUT' and x['requested_seconds']==120 and x['reaped'] and x['last_stage']=='SOLVE_ENTER' and x['stats']=='UNAVAILABLE' for x in a['summary'])
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N190'
scope='N189MODEL/CNF BYTEsame/N190process-validation BYTEsame. ONLYworkerloggingformalnamefix exactdiff; N190failedgatepreserved. Separateprefitpreparepathvar+CRLFbyteguardfailures/codepreserved/NOworkers-keyschanged. N191runtimePASSzeroNOlaunch/spin+nativePHP1skillreap/64Boolean+32tiny(17SAT15exhaustiveUNSAT)cleanbatchEXIT0. ALL4fresh191001/2+global191101/2 JOINTunknownu-G-A SOURCES UNKNOWN_TIMEOUT120sEACH/480.04344parentsecs/intentionalchildkill1REAPED/CNF_DONE+SOLVE_ENTER/allstatsUNAVAILABLE. GateFAIL=>ALL4actual-2matched-globalfitsUNRUN/no retry-extension. Independent2054sourcephysicalcells+10421132ALLsuppliedknownclauses/loadedCNFhashes/processbudget-stages-inputs-nativehashes/7damagesPASS/parent+checkerexit0/notrecoveredkeys. Full1036solecorpus/679bodyprefix+9IV/348suffixnotfit/t=fullpos-1/preexposed/no nativeUNSAT-modelExclusion-language-meaning-solution. AuditSHA256'+sha(P/'audit.json')+'.'
row=['N191','Corrected joint-membership runtime with failed fresh unknown-key source decision gate','OBSERVED',scope,'experiments/iv_membership_sat_fixed/RESULTS.md','Substantively different representation such as independently validated native cardinality or identifying evidence; not longer unchanged deadlines, known truth as recovery, failed source calibration as cipher exclusion or relabeling N190/N191 failures.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N191: runtime passes, four source timeouts; actual/control workers UNRUN.')
