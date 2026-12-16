"""Bind inert sources and literal contexts; never evaluate Lua."""
import copy,csv,hashlib,io,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];REF='f5b9bbd680499302321e83633f4051ac0e85252d'
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
events=[json.loads(s) for s in (HERE/'requests.jsonl').read_text().splitlines()]
assert len(events)==4 and all(r['status']==200 for r in events)
for r in events:
    body=(HERE/r['file']).read_bytes();assert len(body)==r['bytes'] and sha(HERE/r['file'])==r['sha256']
    assert r['url']==r['final_url'] and REF in r['url'] and r['transport']=='urllib HTTPS default trust'
    if 'ETag' in r['headers']:assert r['headers']['ETag'].strip('"')==hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
tree=(HERE/'tree.html').read_text(encoding='utf-8')
for name in ['herm.lua','hermetic.lua','wadsworth.lua']:
    assert f'/noita-eyes/plain/{name}?id={REF}' in tree
    row=next(line for line in tree.splitlines() if f"tree/{name}?" in line)
    assert f"class='ls-size'>{(HERE/(name+'.txt')).stat().st_size}</td>" in row
herm=(HERE/'herm.lua.txt').read_text();wheel=(HERE/'wadsworth.lua.txt').read_text();sample=(HERE/'hermetic.lua.txt').read_text()
active=next(line for line in herm.splitlines() if 'bdmagick' in line and not line.strip().startswith('--'))
parts=re.findall(r'"([^"\\]*)"',active);assert len(parts)==2 and '..' in active;ring=''.join(parts)
texts=re.findall(r'^\s*"([^"\\]*)",\s*$',sample,re.M);assert len(texts)==9 and all(t.isascii() for t in texts)
assert list(map(len,parts))==[38,76] and len(ring)==114 and len(set(ring))==37
specs=[('herm.lua.txt','state:reset()','The demo resets its shared wheel state for each listed sample.'),
       ('herm.lua.txt','state:run(1, 2, message)','The demo drives ring1 and reads ring2.'),
       ('herm.lua.txt','abc.ascii32','The output alphabet is referenced by this identifier; alphabets.lua was not fetched.'),
       ('wadsworth.lua.txt',':find(character, 2 + offset, true)','Search starts after the current input-ring position.'),
       ('wadsworth.lua.txt','mechanism.offset = mechanism.offset + shift','Both rings use one accumulated forward offset.'),
       ('wadsworth.lua.txt','mechanism.offset % #mechanism[ring]','Readout uses that offset modulo the selected ring length.'),
       ('hermetic.lua.txt','return {','Nine literal numbered English sample strings, not established Noita plaintext.')]
claims=[]
for file,needle,scope in specs:
    content=(HERE/file).read_text();at=content.index(needle);claims.append(dict(file=file,needle=needle,line=content[:at].count('\n')+1,sha256=sha(HERE/file),scope=scope))
def validate(c):
    lines=(HERE/c['file']).read_text().splitlines();assert sha(HERE/c['file'])==c['sha256'] and c['needle'] in lines[c['line']-1]
for c in claims:validate(c)
negative=0
for field,value in [('needle','DELIBERATELY_INVALID_125'),('line',1),('sha256','0'*64)]:
    c=copy.deepcopy(claims[0]);c[field]=value
    try:validate(c)
    except AssertionError:negative+=1
    else:raise AssertionError('Damaged context accepted')
report=dict(experiment='N125',status='SOURCE_RECOVERED_NOT_NOITA_MECHANISM',requests=6,web_failures=2,successful_https=4,total_raw_bytes=sum(r['bytes'] for r in events),ref_in_urls=REF,git_tree_or_creator_authentication=False,files={r['file']:r['sha256'] for r in events},active_input_ring_parts=list(map(len,parts)),active_input_ring_positions=len(ring),distinct_input_characters=len(set(ring)),sample_string_lengths=list(map(len,texts)),claims=claims,negative_claim_checks=negative,code_sha256=sha(__file__),bindings={f:sha(HERE/f) for f in ['PROTOCOL.md','web_failures.json','requests.jsonl','fetch.py','fetch_dependencies.py']},scope='Literal source inspection only; no Lua execution/import, ciphertext fitting, supplied plaintext promotion, key/language inference, general Wadsworth exclusion or solution. ascii32 definition unread.')
with (HERE/'report.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N124'
entry=['N125','Previously unread herm.lua community wheel demonstration source recovery','OBSERVED','RECOVERED6requests=2webfail4HTTPS200/18944rawbytes/defaulttrust/noescalation/sourceexec. SamefullrefURLs/tree3filesizes+GitblobETagsconsistentNOTgittree-creatorauth. herm.lua drives wadsworth ring1->2/resetper9numberedHermeticsamples;activeinputring114positions37distinctchars/38+76literalparts. Librarystrictnextoccurrence/forwardsharedoffset/modringread. abc.ascii32definitionUNREAD/not83assertion;sampletextsNOTNoitaplaintext. N22<=41bounddoesNOTcover114;NOTnewNoitagenerator/key/broadfamilyexclusion.7literalcontextbindings+3damages/sourcehasheschecked/noactualfits/corpuschange/meaning/solution. ReportSHA256'+sha(HERE/'report.json')+'.','experiments/herm_source/RESULTS.md','Separately justified complete larger-wheel model with fresh unknown-key recovery or direct construction evidence; not community demonstration/numbered Hermetic samples as actual plaintext, unread ascii32 as verified83alphabet, or old short-wheel bound as general exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N125 source recovered and scoped; no Noita key/solution.')
