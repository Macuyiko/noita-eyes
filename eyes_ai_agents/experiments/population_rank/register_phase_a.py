import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N116'
p=json.loads((HERE/'preflight.json').read_text());b=json.loads((HERE/'benchmark.json').read_text());assert p['status']=='PASS_MECHANICS_ONLY' and p['proposals']==18432 and b['chosen']==dict(particles=8192,epochs=128)
for record in [p,b]:
    for f,h in record['hashes'].items():assert hashlib.sha256((HERE/f).read_bytes()).hexdigest()==h
entry=['N117','Arbitrary-deck interacting-population GPU mechanics and cost phase','OBSERVED',
'NOlanguage/Noitafit:randomnumericONLY18432proposalCPUliteraldeck/fullscoretracesPASS/max6.3665e-12;6140Qaccept2163Qreject3illegalopening2196Fnoop/bothFtypesacceptreject/currentbest/cache/count/RNG/splitlaunch/3clonedcontinuations/256systematicCDFcases. NEWinteractingresamplingnotN08serialstarts;coordination/breadth/budget/hardwareconfounded/noisolatedcause. Random8192x10000cost0.725965s+freshresample0.045152/init7.741230=>frozen8192x128epochs/10485760000moves/106.444sestimated;900worker1000parentcap. FP64nofastmath<=1000launch. GlobalrawrenamingsABSORBEDbyarbitraryQ/equivalentnotnegativecontrols;nextstagecapabilityONLYneedsnewfreeze. N08/N13/N14failuresunchanged/notrecovery/admission/key/language/exclusion/solution. PreflightSHA256'+hashlib.sha256((HERE/'preflight.json').read_bytes()).hexdigest()+'. BenchmarkSHA256'+hashlib.sha256((HERE/'benchmark.json').read_bytes()).hexdigest()+'.',
'experiments/population_rank/RESULTS_PHASE_A.md','Separately frozen fresh random-deck unknown-key recovery before any target fit; mechanics/cost does not establish capability, and equivalent raw renamings cannot identify this larger model.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins;ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N117 mechanics/cost recorded, no recovery or target claim.')
