import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text())
assert a['status']=='PASS_EIGHT_SUPPLIED_SUPPORT_UNIQUENESS_CERTIFICATES' and a['report_sha256']==sha(P/'report.json') and a['producer_sha256']==sha(P/'run.py') and a['checker_sha256']==sha(P/'check.py') and a['protocol_sha256']==sha(P/'PROTOCOL.md')
assert len(r['results'])==8 and all(x['status']=='UNIQUE' and x['keys'][0]['equals_truth'] and x['keys'][0]['suffix_correct']==348 for x in r['results']) and a['tree_nodes_checked']==31 and a['damage_cases']==3
assert sum(x['counts']['matching_edges'] for x in r['results'])==85508
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N134'
entry=['N135','Oracle supplied-support exact progressive key identifiability diagnostic','OBSERVED','ALL8previouslyexposedN134synthetics UNIQUEgivenTRUEsupportS/qandbetaNOTsupplied;exactsourcekeys/348suffixcodesEACH. Sixrootcases+10plant1+15conjugate1=31nodes/85508matchingedges/below10000nodes5medgesEACH/no retries. Arbitraryq83/fixed+1/perpanelbases/gaugesq0beta0/ordinaryfirsts;repeat-labeldifferenceAC+AllDifferent+matching/baseDFS/exactalternativematchingchecks. IndependentliteraloccurrenceAC/ALL31complete-treebranches-prunes/alternating-cycleuniqueness/8288codecells/32tiny3840gaugedkeys/3damagesPASS;explicitambiguous+zerobudgetUNKNOWNpreflight. Fouroriginals/fourequivalentrenamingsNOT8independentsamples/negativestatcontrols. TrueSoracleNOTblindkeyrecovery/N134failedgateUNCHANGED/unknownSsearchUNCALIBRATED. Full1036shape688prefix348suffix/noactualfits/key-language-meaning-solution/exclusion. AuditSHA256'+sha(P/'audit.json')+'.','experiments/progressive_identifiability/RESULTS.md','Separately frozen fresh blind support-focused inference plus conditional exact completion; not trueS oracle as blind recovery, these synthetics as proof of Noita identifiability, equivalent conjugacies as independent replications or N134failure rewritten.']
b=io.StringIO(newline='');csv.writer(b,lineterminator='\r\n').writerow(entry);after=before+b.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N135 oracle identifiability recorded; unknown support/actual puzzle remain unresolved.')
