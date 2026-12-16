import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text())
assert a['status']=='PASS_ALL_SOURCE_WINDOW_RANK_CONFLICT_CERTIFICATES'
assert a['report_sha256']==sha(P/'report.json') and a['producer_sha256']==sha(P/'run.py') and a['checker_sha256']==sha(P/'check.py')
assert a['candidate_windows_checked']==15561410 and a['prefix_survivors_checked']==794 and a['full_survivors']==0 and a['damage_cases']==3
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N145'
entry=['N146','Finnish Grimm 1876 collection all-window endpoint repeat-rank source test','OBSERVED','ALL15561410windows/36cases fail necessary full repeat-rank constraints;794prefixsurvivors/all fullconflicts. Exact currentGutenberg45046/Hahnsson1876Grimmcollection/twoNFCnormalizers/h0ordinaryfirst+h1discard-reset/eachpanel/MTF83arbitraryinitialdeck+fixedrankmap only;MTBequivalent. Pre-acquisition collection-cap amendment preserved/no outcome-driven edition choice. All1036actual retained/688or679prefix/348suffix/retrospective/sourceassignment hypothesis. Independentallstartfirst-conflictcertificates+794frozenforecasts/81662physicalfixtures174436events/3840tinykeys/16suppliedkeyplants16576cells1274correct4294unknownZEROwrong/3damagesPASS.16globalrenamings exact equivalent/same scan budget/not statistical negatives. Checker encodingalias executionfailure corrected before analysis/producer unchanged. No generalSnowWhite-Finnish-cipher exclusion/key-meaning-solution. AuditSHA256'+sha(P/'audit.json')+'.','experiments/lumikki_rank_source/RESULTS.md','New independently motivated mechanism or construction evidence; different editions/normalization/header/update rules require new protocol. Not selected LUMIKKI CRC relation as source proof or supplied-key calibration as blind recovery.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N146 scoped source/rank exclusion registered; puzzle remains unsolved.')
