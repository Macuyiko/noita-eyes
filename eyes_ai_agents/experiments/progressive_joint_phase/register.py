import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());assert a['status']=='PASS_EXACT_JOINT_PHASE_NEIGHBORHOOD_IMPROVEMENTS' and a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py') and r['producer_sha256']==sha(P/'run.py') and a['assignment_optima_checked']==1328 and a['damage_cases']==3
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N151'
entry=['N152','Exact joint whole-ordering and one-panel-offset N151fixed-point neighborhood','OBSERVED','EXPOSEDsyntheticoriginal108->105/conjugate107->103prefixviolations;selectedmoves44/38qcoordinates/18and20improvingphasecandidates. FixedS37/otherbases/gauges0/all8panels83basevalues/1328completeqassignments0.5685042seconds. IndependentALL1328duals8929472inequalities/3840tinyq-phaseoracles/3damagesPASS. Exactonlythisneighborhood/twofrozenkeys/notjointallbeta-S/globalkeyidentification;noiterativedescent/suffixevaluation/freshcalibration/actualfit/letters-meaning-solution. Conjugateequivalent/notindependentsample/pvalue;N151failureUNCHANGED/full1036retained/688prefix348unusedsuffix. AuditSHA256'+sha(P/'audit.json')+'.','experiments/progressive_joint_phase/RESULTS.md','Separately frozen fresh joint q/phase recovery gate; not old improved prefix score as recovered key, more same-state descent as fresh calibration or fixed-S neighborhood minimum as full model optimum.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N152exact neighborhood improvements recorded; fresh recovery unproved.')
