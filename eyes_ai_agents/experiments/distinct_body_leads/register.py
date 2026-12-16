import csv
import hashlib
import io
import json
from pathlib import Path
root=Path(__file__).resolve().parents[2];here=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
hashes={f:sha(here/f) for f in ['PROTOCOL.md','RESULTS.md','results/search.json','results/open.json','results/code.json','register.py']}
for f in ['results/search.json','results/open.json','results/code.json']:assert json.loads((here/f).read_text(encoding='utf-8'))
with (here/'results/bindings.json').open('x',encoding='utf-8') as f:json.dump(dict(hashes=hashes,queries=4,unique_url_attempts=6,open_requests=6,rendered_pages=4,failed_requests=2,claim_scope='Read-only technical triage; no independent source algorithm/authorship verification, target fitting or solution.'),f,indent=2)
p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N102'
entry=['N103','Bounded distinct primary body-mechanism source triage','OBSERVED','4queries/6uniqueURLopenattempts/4rendered2failedUNKNOWN;AzertinvREADME+2codefilesgiveindexrotation/modularpower/seededsamplingdemonstrationsNOTNoitakey/decoder/newindependentconstraint. Garethrootonly/knownN78notebookunopened;Akitree+herm.luawebfailuresNOTexclusions. RenderedJSONstringshashboundnotHTTP/commitauth;secondarysummaryclaims/remoteinstructionsnotadopted. Noactualcipherfits/foreignexecution/contact/posts/creatorauth/solution.','experiments/distinct_body_leads/RESULTS.md','Distinct inspectable construction evidence or substantively different calibrated inference; not repeated repo headlines/summaries as confirmation or inaccessible source as negative result.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins;p.write_bytes(after);m.write_bytes(b''.join(updated));print('N103 source triage recorded; prior ledger bytes and other pins preserved.')
