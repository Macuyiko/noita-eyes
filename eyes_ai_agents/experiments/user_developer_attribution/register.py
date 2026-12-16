import csv
from datetime import datetime,timezone
import hashlib
import io
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;root=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=json.loads((HERE/'receipt.json').read_text(encoding='utf-8'))
for f,h in r['hashes'].items():assert sha(HERE/f)==h
assert r['message_url'] in (root/'experiments/construction_sources/claims.json').read_text(encoding='utf-8')
assert r['message_text'] in (HERE/'message.txt').read_text(encoding='utf-8') and r['source_kind']=='USER_RETRIEVED_TRANSCRIPT_IN_CONVERSATION'
decoded=datetime.fromtimestamp(((int(r['message_id'])>>22)+1420070400000)/1000,timezone.utc).isoformat(timespec='milliseconds');assert decoded==r['snowflake_utc']=='2021-04-02T20:54:51.548+00:00'
assert sha(root/'data/corpus.json')==r['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276' and r['actual_fits']==0 and not r['solution_claim']
with (HERE/'bindings.json').open('x',encoding='utf-8') as f:json.dump(dict(hashes={s:sha(HERE/s) for s in ['message.txt','record.py','receipt.json','RESULTS.md','register.py']},N51_claims_sha256=sha(root/'experiments/construction_sources/claims.json'),scope='Transcript integrity, same-link provenance and snowflake arithmetic only; no independent Discord identity/message authentication.'),f,indent=2)
p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N107'
entry=['N108','User-retrieved linked developer-role eye-symbol attribution transcript','OBSERVED','USERreportsNollaArvi/NoitaDevelopers4/2/21,10:54PM:Petri did eye symbol stuff/Olli fungalshift. SameoriginalDiscordURLasN51C03/C04/ONEsourcechain;agentonlyvieweduserreply/notUI/API/export. SnowflakeUTC2021Apr02T20:54:51.548arithmeticonlyNOTidentityauth. SupportsreportedPetriinvolvement;cipherdesignvsrendering/bothUNSPECIFIED/precedingmessagepending. Transcript/receipt/oldlink/hashbindingsrecorded;N51historicalapp-shellfailureunchanged/noHTTP/cipherfit/key/language/meaning/solution.','experiments/user_developer_attribution/RESULTS.md','Original surrounding context or direct construction evidence; not broad eye-symbol attribution as precise cipher authorship or a deck/PRNG/plaintext constraint.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins;p.write_bytes(after);m.write_bytes(b''.join(updated));print('N108 user transcript registered; source scope preserved.')
