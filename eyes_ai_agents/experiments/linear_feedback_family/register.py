import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N122'
a=json.loads((HERE/'results/audit.json').read_text());index=json.loads((HERE/'results/index.json').read_text())
assert a['status']=='PASS_COMPLETE_LINEAR_FEEDBACK_AUDIT' and a['index_sha256']==sha(HERE/'results/index.json') and a['code_sha256']==sha(HERE/'check.py')
assert a['fits']==76 and a['profiles']==50464 and a['all_planted_coefficients_recovered'] and all(m['admitted'] for m in index['modes'].values())
entry=['N123','Complete numeric linear ciphertext-feedback coefficient and homophonic map search','OBSERVED',
       'NOcoherentplaintext/all36fullreadings4144chars. ALL8freshplantsPASS>=90%train/suffix/trueaall8. Exactfamilycode=(C-a*previous)mod83/aALL0..82/previous0reset/ordinaryfirstcells/sharedF83;nonzerocurrentcoef+shiftabsorbedF/notarbitraryQ-IV-clocks. 76fitsEACH83*8*250k/12616000000moves/allnormalexit0reaped150.657summedprocesss/no600search720parentcaps. Actuala72/33/33/23;controls>=actual7/10/10/13of16;maxmode10/16. Wholeequality-preservingN98globalcontrols/samefamilybudget/a0invarianceNOTindependentreplication/pvalue. Independent4CounterLMs/50464profiles4339904codecells/RNGmilliondrawendpoints/freshscores/selection/source/eval/3damagesPASS;26624CPU-GPUtraces5.01e-12/preflight20086codec34030gauge8288sourcecells. Dependencyimportfailedthenexplicitruntimecommand/noalgorithmresultchange. Retrospective688prefix348suffix/solefull1036/no historicalkey-language-mechanism/familyexclusion/solution. AuditSHA256'+sha(HERE/'results/audit.json')+'.',
       'experiments/linear_feedback_family/RESULTS.md','Substantively different identifying constraints or independent construction evidence; not coefficient/chunk/header/budget retuning or selected fragments/control rank as plaintext or family exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N123 calibrated no-lead result recorded; no exclusion/solution.')
