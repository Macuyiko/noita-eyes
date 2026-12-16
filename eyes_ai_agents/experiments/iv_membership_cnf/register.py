import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_IV_MEMBERSHIP_CNF_AUDIT' and a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py') and a['native_solver_calls']==a['actual_cnf_calls']==0 and a['full_clauses_checked']==10421132 and a['damage_cases']==6
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N188'
scope='VALIDATIONONLY N188IV/cap30/arbitraryreserve/allcycletypes JOINTunknownu via inactivefixed dummy/P83permutation/Zonehot/Mrecurrence/conditional83heads. NEWcomplete thresholdCOUNTERSeverytime+final-threshold equalitylinks encode conserved sumM[t]=|A|; entailedNOTmodelchange/speedclaim. Fullschema204162vars2605283clauses/56357conditionalunits/4suppliedfresh189001/2+global189101/2 witnesses/10421132ALLclauses independentlychecked. 12288primaryassignmentsEXHAUSTED+64random/16localgate/128countervectors/2054physicalsourcecells/6damagesPASS; auxiliaryuniquenessgate+inductionNOTfullauxexhaustion. Bothproducer-checkerexit0. ZERO nativecalls-actualCNF-unknownkeyfit-feasibility-exclusion-language-meaning-solution. Full1036solecorpus/679prefix348suffixnotfit/t=fullpos-1/T89/preexposed. Exactinput-key-code-CNF-witnesshashesbound/N50failuresunchanged. AuditSHA256'+sha(P/'audit.json')+'.'
row=['N189','Joint IV arbitrary-permutation membership CNF with conserved layer cardinalities','OBSERVED',scope,'experiments/iv_membership_cnf/RESULTS.md','Separately frozen native runtime/process policy and fresh JOINT unknown-key decision gate before actual fits; not complete supplied-witness validation as key recovery, entailed counters as observed signal, or native unproved UNSAT/timeouts as exclusions.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N189: joint conservation CNF validated; native recovery/target fits UNRUN.')
