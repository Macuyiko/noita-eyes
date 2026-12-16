import csv
import hashlib
import io
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;root=HERE.parents[1]
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
original=read(HERE/'results/http_receipt.json');retry=read(HERE/'results/http_retry.json');assert retry['failed_receipt_sha256']==sha(HERE/'results/http_receipt.json') and original['total_explicit_requests']==6 and retry['total_explicit_requests']==9
assert len(original['records'])==len(retry['records'])==3 and all('No such host' in v['error'] for v in original['records']);texts=[]
for v in retry['records']:
    p=HERE/v['file'];assert v['status']==200 and p.stat().st_size==v['bytes'] and sha(p)==v['sha256'];texts.append(p.read_text(encoding='utf-8'))
assert sum(v['bytes'] for v in retry['records'])==21747
anchors=[['int DrawACard','deck_of_cards[r] = deck_of_cards[ deck_of_cards.size() - 1 ]','deck_of_cards.pop_back()','for( int i = 0; i < 6; ++i )','DrawACard( deck_of_cards )'],['Global_LGMRandom::Next()','127773L','16807 * lo - 2836 * hi','4.656612875e-10','// #define CENG_USE_C_RAND','// #define CENG_USE_FAST_RAND','return ceng::Global_LGMRandom::Random( low, high )','time(NULL)'],['return low+(int)((double)(high-low + 1)*(double)Next() )','void SetRandomSeeds','class Global_LGMRandom']]
for text,needles in zip(texts,anchors):
    for needle in needles:assert needle in text
files=['PROTOCOL.md','RESOLUTION.md','acquire.ps1','retry.ps1','RESULTS.md','register.py','results/web_initial.json','results/http_receipt.json','results/http_retry.json']+[v['file'] for v in retry['records']]
with (HERE/'results/bindings.json').open('x',encoding='utf-8') as f:json.dump(dict(hashes={s:sha(HERE/s) for s in files},literal_contexts=anchors,requests=9,original_failures_preserved=True,original_source_execution=False,full_commit_resolved=False,scope='Source-byte integrity/literal context only; no authenticated Eyes construction or independently executed source semantics.'),f,indent=2)
p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N108'
entry=['N109','Targeted Petri public explicit random-card draw and generator source inspection','OBSERVED','Threeoriginalfiles21747bytes:swaplast/pop DrawACard;source-defaultPM16807Schrage/inclusivebinary64integerdraw/explicitseedoverridevsclockinit. ACTUALprogram11binarycards/interleaveddierollsNOT83shuffle/cipher/smallseed/MTF. AdaptedpipelinewouldbeNEWmodelassumptionsnotEyesfact.3webfail+3sandboxDNSfail;developer-requiredSAME3URIescalatedretry200=>9requests/notoriginalsixbudgetsuccess/RESOLUTIONpreserved. Fullcommitunresolved/abbrev-refbytehashesnotgittree/authorauth. Literalcontexts/receipthashesbound/noexternalcodeexec/import/actualcipherfits/key/language/solution.','experiments/petri_draw_sources/RESULTS.md','Separately frozen complete adapted generative model with fresh unknown-key recovery and equal-budget controls, or original Noita construction evidence; not draw primitive/author style as cipher update or bounded seed fact.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins;p.write_bytes(after);m.write_bytes(b''.join(updated));print('N109 registered; failure/retry and source-only scopes preserved.')
