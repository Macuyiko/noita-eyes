import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_IV_RESERVE_EXACT_AUDIT' and not a['source_gate_passed'] and a['report_sha256']==sha(P/'report.json') and a['inputs_sha256']==sha(P/'inputs.json') and a['checker_sha256']==sha(P/'check.py') and a['audit_core_sha256']==sha(P/'audit_core.py')
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N183'
scope='N183IV/non-top30cap/FULL82tokenq-bijection+support feasibility. Fresha1source184001+global184101 SAT26077tests82statesEACH/exactnormalizedsuppliedq-S/348suffixmembership; supplieduNOTblindhead-generalkeyrecovery. Fresha2source184002+global184102 BOTHUNKNOWN_TEST_CAP1mEACH/3734-3751states/3704-3720closednodes; trueqseparatelyvalidNOexclusion. ALLFOURsourcegateFAIL=>ALL664actual-controlbranchesUNRUN/no retry-budgetextension. Limits1mtests15kstates5sEACH/model-searchunchanged. Independent50tiny13950qoracles4closednodes/7424sourcepartialclosednodes/2054physicalsourcecells/4damagesPASS. FIRSTprefitStopIterationexit1saved:originalmod3fixtureemptyrootnotbranch; addreflectedmod5fixtureONLYbefore sourceinputs/secondproducer+checkerexit0. All4knownsourcefitsretained/preexposedtarget/full1036/679prefix348suffixnotsearch/b=fullpos-1. No actualkey-language-meaning-newmodelexclusion-solution. AuditSHA256'+sha(P/'audit.json')+'.'
row=['N184','Full IV-reserve token placement with failed even-stride source decision gate','OBSERVED',scope,'experiments/iv_reserve_exact/RESULTS.md','Substantively justified even-orbit propagation with fresh calibrated source decision gate, or identifying evidence; not longer unchanged budgets, partial subproofs as full exclusion, supplied truth as found or bypassing failed all-four gate.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N184: source decision gate failed; all target/control searches UNRUN.')
