import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_IV_RESERVE_CAPACITY_AUDIT' and not a['source_gate_passed'] and a['report_sha256']==sha(P/'report.json') and a['inputs_sha256']==sha(P/'inputs.json') and a['checker_sha256']==sha(P/'check.py') and a['audit_core_sha256']==sha(P/'audit_core.py')
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N184'
scope='N183/N184MODELUNCHANGED/IV30cap/FULL82q. NEWa2state-entry ALLremaining-token two-bin parity/richnesscapacity logicallynecessary; fixedAmaxBmonotonic. SAME1mtests15kstates5s. Fresha1source185001+global185101SAT26077tests82states/exactnormalizedq-S/348suffix;fresh a2source185002+global185102UNKNOWN_STATE_CAP15kEACH/192127-189175tests/14363-14372capacityprunes. ALLFOURgateFAIL=>ALL664actual-controljobsUNRUN/no extension-retry/NOTcausalspeedcomparisonfreshsources. Independent20608capacityfixturesEXHAUSTIVEbinallocation/50tiny3964344qoracles9closednodes/29989sourcepartialclosednodes/2054physicalsourcecells/5damagesPASS. CapacityMRVvaluefilterNOTimplemented/currentMRVuniononly. Bothproducer-checkerexit0/N184failurepreserved. Full1036/679prefix348suffixnotfit/b=fullpos-1/preexposed/no actualkey-language-meaning-newexclusion-solution. AuditSHA256'+sha(P/'audit.json')+'.'
row=['N185','Two-orbit completion capacity with failed fresh full-token source decision gate','OBSERVED',scope,'experiments/iv_reserve_capacity/RESULTS.md','Substantive capacity-filtered branching with separately validated predicate/fresh sources, or identifying evidence; not more unchanged states, prune counts as recovery, partial proofs as exclusions or bypassing failed all-four gate.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N185: capacity sound; source gate failed; target/control searches UNRUN.')
