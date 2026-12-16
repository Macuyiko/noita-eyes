import copy,csv,hashlib,io,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=HERE/'alphabets.lua.txt';body=source.read_bytes();text=body.decode();requests=[json.loads(s) for s in (HERE/'requests.jsonl').read_text().splitlines()];assert len(requests)==1
r=requests[0];assert r['status']==200 and r['url']==r['final_url'] and r['bytes']==len(body)==1063 and r['sha256']==sha(source)
assert r['headers']['ETag'].strip('"')==hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
match=re.search(r'ascii32\s*=\s*new\{first=(\d+),\s*length=(\d+)\}',text);assert match
first,length=map(int,match.groups());assert (first,length)==(32,83)
needles=['ascii32 = new{first=32, length=83}', 'first + (byte(definition.length) or 1) - 1', 'for i=first, last do', 'bet = bet .. string.char(i)']
claims=[dict(needle=n,line=text[:text.index(n)].count('\n')+1,source_sha256=sha(source)) for n in needles]
def verify(c):assert sha(source)==c['source_sha256'] and c['needle'] in text.splitlines()[c['line']-1]
for c in claims:verify(c)
negatives=0
for field,value in [('needle','ascii32 = new{first=32, length=95}'),('line',1),('source_sha256','0'*64)]:
    c=copy.deepcopy(claims[0]);c[field]=value
    try:verify(c)
    except AssertionError:negatives+=1
    else:raise AssertionError('Changed source context accepted')
old=ROOT/'experiments/herm_source/report.json';arc=ROOT/'experiments/wheel_arc_bound/audit.json';a=json.loads(arc.read_text());assert a['status']=='PASS_EXACT_SCOPED_WHEEL_ARC_CERTIFICATES' and a['source_max_next_gap']==66
report=dict(experiment='N127',status='RESOLVED_ASCII32_IS_83_ORDERED_BYTES',first=first,length=length,last=first+length-1,ascending_bytes=list(range(first,first+length)),claims=claims,negative_checks=negatives,requests=1,raw_bytes=1063,source_url=r['url'],code_sha256=sha(__file__),bindings={f:sha(HERE/f) for f in ['PROTOCOL.md','fetch.py','requests.jsonl','alphabets.lua.txt']},N125_report_sha256=sha(old),N126_audit_sha256=sha(arc),scope='Community source output definition resolved; N126explicitnumeric83hypothesis matches its ascending output ordering under outputbyte=canonicalvalue+32. No new target fit or changed N126model; no creator/authenticated Noita construction/key/plaintext/language/solution.')
with (HERE/'report.json').open('x') as f:json.dump(report,f,indent=2)
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N126'
entry=['N127','Recovered demo ascii32 output alphabet definition and N126 scope binding','OBSERVED','ONEHTTPS200/1063bytes/defaulttrust/noLuaexec. Literalascii32=new{first32,length83};constructorascendingcharloop=>bytes32..114EXACT83/not95.4linecontext/hashclaims+3damages/GitblobETagconsistentNOTtree-creatorauth. SeparatelyresolvesN125unreaddependencywithoutrewritingoldcap;N126explicitnumeric83orderMATCHESdemo underbyte=canonical+32/hypothesis. Demo114input37chars/maxgap66/reset0liesinnamedN126excludedfamily;notallWadsworth/outputpermutations/longmoves/panelphases. No newactualgraph/key/plaintext/language/solution/sourceauth. ReportSHA256'+sha(HERE/'report.json')+'.','experiments/herm_alphabet/RESULTS.md','Independent construction evidence or distinct surviving model/inference; not unread-alphabet uncertainty retained after recovery, source byte order as historical Noita proof, or N126scoped contradiction as arbitrary-wheel exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();oldhash=hashlib.sha256(before).hexdigest().encode();newhash=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(oldhash+b'  ');line=newhash+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N127 source alphabet resolved to83 ascending bytes; no new target search/solution.')
