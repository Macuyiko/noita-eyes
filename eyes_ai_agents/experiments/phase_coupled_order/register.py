import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text())
a=read(HERE/'results/audit.json');ix=read(HERE/'results/index.json');assert a['status']=='PASS_PHASE_COUPLED_PIPELINE_AUDIT' and a['index_sha256']==sha(HERE/'results/index.json') and a['code_sha256']==sha(HERE/'check.py')
assert ix['performed']==['plant0','plant1'] and not ix['capability_gate'] and ix['actual_fits']==0 and len(ix['unrun'])==6
exact=[read(HERE/'results'/n/'exact/result.json') for n in ix['performed']];estimate=[read(HERE/'results'/n/'estimator/result.json') for n in ix['performed']]
assert all(r['fit']['status']=='UNKNOWN' and r['fit']['q'] is None and r['exitcode']==0 and r['reaped'] and not r['kill_requested'] for r in exact)
walls='/'.join(f"{r['fit']['native_wall']:.6f}" for r in exact);edges='/'.join(str(r['fit']['model_counts']['distinct_edges']) for r in exact);invalid='/'.join(str(r['fit']['selected']['invalid']) for r in estimate);process=sum(r['elapsed_seconds'] for r in exact+estimate)
w=read(HERE/'results/encoded_witness_audit.json');assert w['status']=='PASS_GIVEN_KEYS_PHASE_MODEL_CONSTRAINTS_NOT_RECOVERY'
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N129'
entry=['N130','Stationary soft hint and exact relative output order/shared phase recovery capability','OBSERVED',
       'FIRST2freshpipelinesUNKNOWN/noq/native300REQUESTobserved'+walls+';remaining2original+4conjugatesUNRUN/ZEROactualfits. EXACTsamefixedcommunity114ring/37char/Gmax66asN128;bijectiveq=(r+h)mod83/r(anchor)0/all83!orders/nonfirstdrelative/firstdphase. UnchangedN129prefixestimator2mproposalscase/8profiles664phases->SOFThint/r-h normalization;prefixviolations'+invalid+'/sharededges'+edges+'/NOtruth-suffix/hardband. CP1worker/seed130/infinitydet/repair_hintTrue/hint_conflict_limit10000;bothnormalexit0reaped/'+f'{process:.6f}'+'summedstageprocesss/no120estimator360exactkill. Nativecounters80346branches0recordedconflictsNOTnohintrepairwork/causalbenchmark. Independent4164modularequations/32tinyqoraclesALL16VALIDpositives+invalidsoftHints;8288givenkeycells/16profiles1328phasecandidates/eigen-RNG-source-selection-codec-hintlineages/runtime-gate-hash/3damagesPASS. GIVENtruth'+str(w['total_variables'])+'domains'+str(w['total_constraints'])+'serializedconstraints5504prefixcells+3damagesPASS/noSolve-hint-retry=>existingencodedsolutionsNOTrecoveredkeys. Full1036unchanged/retrospective688prefix348suffix/no actualkey-language-meaning-solution/familyexclusion/N128N129unchanged. AuditSHA256'+sha(HERE/'results/audit.json')+'.',
       'experiments/phase_coupled_order/RESULTS.md','Independent identifying information or substantively different inference; not larger repair time/hint-conflict limits/seeds, hardening hints to rewrite failure, source-estimated approximate order as plaintext or UNKNOWN as arbitrary-wheel exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N130 combined pipeline recovery failure recorded; no actual fit/exclusion/solution.')
