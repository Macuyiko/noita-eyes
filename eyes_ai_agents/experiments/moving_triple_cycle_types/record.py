import csv
import hashlib
import io
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]
ledger=ROOT/'ledger.csv'; rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8-sig')))); known={r['id'] for r in rows}
entries=[('N722','triple_intersection_transport','Transported pair-intersection quotient and exact local counts','Full1036/commonchart moving84triple addresses/four hypothetical equal-input words. Actual2277pairclasses maxdegree6, both full N718 sources2287/2346; all0 fixed values/no deductions.16true geometric fixtures retained.97n5marked types13valid survive32invalidreject52invalidsurvive; impossible84cycle SURVIVES so weak relaxation not chart compatibility. Independent BFS-vsDSU,setDP-vsbitset,literaltransport,truecharts PASS.','Different global identifying constraints; not saturated local counts as chart/key or no contradiction as evidence for this mechanism.'),('N723','moving_triple_cycle_types','Moving-triple initial-slot action cycle completion leaves two stutter types','All30S9card partitions exact induced84triple inventories and closedcycle/path packing. Actual word maps allow15/18/14/2types; stutter10fixedtokens+paths3/2/2 forces1^6+3 or1^5+4. Conditional commonchart/equalinputwords, not actualmechanism/key. N718sources10/22/18/25 and2/4/10/25 expose weaker stutter controls; gates remainfailed.16geometric+2physicaltrue types retained209tinyexact oracles84cycnegativePASS. Independentcycleindex/Burnside-divisor counts/histogrampacking/rawtransportPASS0.109sproducer.','Use derived global cycle restrictions in separately frozen inference, with full physical replay/recovery gate; no marginal completions as sharedchart, or hand-exposed deduction as blindprediction.')]
for ident,folder,title,scope,revisit in entries:
    base=ROOT/'experiments'/folder; audit=json.loads((base/'audit.json').read_text()); digest=hashlib.sha256((base/'result.json').read_bytes()).hexdigest()
    assert audit['status']=='PASS' and audit['result_sha256']==digest
    if ident in known: continue
    values=[ident,title,'OBSERVED',scope+' ResultSHA256='+digest,f'experiments/{folder}/RESULTS.md',revisit]
    stream=io.StringIO(newline=''); writer=csv.writer(stream,quoting=csv.QUOTE_ALL,lineterminator='\r\n'); writer.writerow(values)
    with ledger.open('a',encoding='utf-8',newline='') as f: f.write(stream.getvalue())
    print(ident,digest)
manifest=ROOT/'SHA256SUMS.txt'; content=manifest.read_text(); digest=hashlib.sha256(ledger.read_bytes()).hexdigest()
content,count=re.subn(r'(?m)^[a-f0-9]{64}(?=  ledger\.csv$)',digest,content); assert count==1
manifest.write_text(content,encoding='utf-8',newline='\n')
