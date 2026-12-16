import csv
import hashlib
import io
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;root=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
context=(HERE/'context.txt').read_text(encoding='utf-8');anchors=['the secrets in the game tend to be more personal to whichever dev made them','Ah its not collaborative?','the sun stuff is mostly "my" thing','the steel chest questline is largely Antti\'s handiwork']
assert all(v in context for v in anchors)
receipt=dict(record='N110',source_kind='USER_PROVIDED_PRECEDING_DISCORD_CONTEXT',same_message_url=json.loads((HERE/'receipt.json').read_text(encoding='utf-8'))['message_url'],hashes={f:sha(HERE/f) for f in ['context.txt','message.txt','receipt.json','CONTEXT_RESULTS.md','register_context.py']},literal_anchors=anchors,
    interpretation='Reported discussion of secret ownership strengthens Petri/Eyes-secret attribution; encoding and precise implementation/sole authorship unspecified.',
    provenance='Same N51/N108source chain; user transcript only, no independent UI/API/account/role verification.',actual_cipher_fits=0,solution_claim=False)
with (HERE/'context_receipt.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2,ensure_ascii=False)
p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N109'
entry=['N110','User-provided surrounding secret-ownership discussion for linked Petri attribution','OBSERVED','USERcontextplacesN108ArviPetriEyestextafter34thorb/collaborationquestion/personaldeveloperownership/sunArvi+steelchestAnttiexamples. StrengthensreportedPetriownershipofEyesSECRETvsisolatedsymbolwork;notsoleauthor/cipherimplementation/seed/key/language/papersolvability. SameN51/N108sourcechain/notindependentconfirmation;agentonlyreadusertranscript/notDiscordUI/API/accountauth. Oldmessage/receipt/pending-contextassessmentpreserved/supplementhashbound/noadditionalHTTP/contact/cipherfit/solution.','experiments/user_developer_attribution/CONTEXT_RESULTS.md','Direct construction evidence or separately justified calibrated hypothesis; not ownership context as a specific RNG/deck/MTF/seed-range constraint.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins;p.write_bytes(after);m.write_bytes(b''.join(updated));print('N110 surrounding context recorded; original intake preserved.')
