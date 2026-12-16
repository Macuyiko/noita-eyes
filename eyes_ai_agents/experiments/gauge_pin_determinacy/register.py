import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((HERE/'audit.json').read_text());r=json.loads((HERE/'report.json').read_text());assert a['status']=='PASS_TWO_SOLVE_RULE_COUNTEREXAMPLE_AND_NULLSPACE_ORACLES' and a['report_sha256']==sha(HERE/'report.json') and a['code_sha256']==sha(HERE/'check.py') and r['code_sha256']==sha(HERE/'run.py')
assert a['small_systems']==192 and a['false_two_solve_systems']==41 and a['full_permutation_witnesses']==2 and a['damaged_certificates_rejected']==3
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N132'
entry=['N133','Exact gauge-shift pin-determinacy counterexample and nullspace correction','OBSERVED','GENERALtwo-reference+unique-positionruleINSUFFICIENT:GF83x-ref-u=1/freeu0gives(ref,x)0,1and7,8=>shift7exportsx1;fixedref0validx2,u1DISPROVESforcedx. BOTHrawassignmentsinjective/complete83permutationextensions;6889pairs82injectivealternatives. Nullspacebasis(0,1,1)changesx=>onlyrefforced. Independent192GF3/5gaugeinvariantoracles67776assignments/completeaffinespans;two-solvefalsepins41systems/nullspaceforcedsetsALLexact/3damagedcertsPASS. Logicalcriterionlocallymodeledunderfreezero canonicalsolve;NOforeignGFSystemAPIexec/actual16pinsverdict/actualplaintextalignmentclaims. NullspaceexactLINEARdeterminacy/soundpossiblyincompletewithAllDifferent/notkeyrecovery. Solefull1036unchanged/no actualvaluesfits/key-language-meaning/familyexclusion/solution. AuditSHA256'+sha(HERE/'audit.json')+'.','experiments/gauge_pin_determinacy/RESULTS.md','Use full nullspace/independent identifying evidence before adopting key coordinates; a new blind progressive-recovery model must not inherit source pins, and this general counterexample does not classify actual16pins or reject the progressive family.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N133 verified logical counterexample recorded; actualpins/puzzle remainunresolved.')
