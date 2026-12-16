import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_IV_RESERVE_DOMAINS_AUDIT' and not a['source_gate_passed'] and a['report_sha256']==sha(P/'report.json') and a['inputs_sha256']==sha(P/'inputs.json') and a['checker_sha256']==sha(P/'check.py') and a['audit_core_sha256']==sha(P/'audit_core.py')
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N185'
scope='N183MODELUNCHANGED/IV30cap/FULL82q. NEWfasttwo-binorderstatisticpredicate/childcapacity-FILTEREDMRVdomains; exactrelaxationproof. Same1mtests15kstates5s. Fresha1source186001+global186101SAT26077tests82states/exactnormalizedq-S/348suffix;fresh a2source186002+global186102UNKNOWN_TEST_CAP1mEACH/5823-5671states/.265-.350secs/155037-152709domaincapacityprunes. ALLFOURgateFAIL=>ALL664actual-controlUNRUN/no retry-extension/NOTcausalcomparison. Independent20608capacitycasesEXHAUSTIVEbinoracle/50tiny3964344q9closednodes/11486sourcepartialclosednodes/2054physicalsourcecells/5damagesPASS; allcapacityfilteredrankcoveragechecked. Bothproducer-checkerexit0/N184N185failurepreserved. Full1036/679prefix348suffixnotfit/b=fullpos-1/preexposed/no actualkey-language-meaning-newexclusion-solution. AuditSHA256'+sha(P/'audit.json')+'.'
row=['N186','Capacity-filtered MRV domains with failed fresh even-stride decision gate','OBSERVED',scope,'experiments/iv_reserve_domains/RESULTS.md','Substantive inference or separately declared realistic resource budget justified by measured subsecond gate and user time authorization; preserve failed results, fresh sources/equal controls, no retroactive success or UNKNOWN exclusions.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N186: filtered domains sound; fresh source gate failed; actual/control UNRUN.')
