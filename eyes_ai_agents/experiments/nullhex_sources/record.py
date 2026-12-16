"""Verify inert source receipts/extraction/literal contexts, not remote semantics."""
import copy,csv,hashlib,io,json,re
from html.parser import HTMLParser
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
events=[json.loads(s) for s in (HERE/'requests.jsonl').read_text().splitlines()];assert len(events)==2 and all(r['status']==200 for r in events)
for r in events:assert r['url']==r['final_url'] and sha(HERE/r['file'])==r['sha256'] and (HERE/r['file']).stat().st_size==r['bytes']
class Scripts(HTMLParser):
    def __init__(self):super().__init__(convert_charrefs=False);self.active=False;self.parts=[];self.scripts=[]
    def handle_starttag(self,tag,attrs):
        if tag=='script' and dict(attrs).get('type')=='application/json':self.active=True;self.parts=[]
    def handle_data(self,data):
        if self.active:self.parts.append(data)
    def handle_endtag(self,tag):
        if tag=='script' and self.active:self.scripts.append(''.join(self.parts));self.active=False
def walk(obj):
    if isinstance(obj,dict):
        if isinstance(obj.get('rawLines'),list):yield obj['rawLines']
        for v in obj.values():yield from walk(v)
    elif isinstance(obj,list):
        for v in obj:yield from walk(v)
for rec in read(HERE/'extraction.json'):
    file=HERE/(rec['name']+'.html');assert sha(file)==rec['html_sha256'];parser=Scripts();parser.feed(file.read_text(encoding='utf-8'));sources=[]
    for script in parser.scripts:
        try:obj=json.loads(script)
        except json.JSONDecodeError:continue
        sources += [lines for lines in walk(obj) if lines and rec['name'].split('.')[0] in '\n'.join(lines[:3])]
    assert len(sources)==1 and len(sources[0])==rec['lines'];normalized=('\n'.join(sources[0])+'\n').encode();assert (HERE/(rec['name']+'.source.txt')).read_bytes()==normalized and sha(HERE/(rec['name']+'.source.txt'))==rec['normalized_source_sha256']
specs=[('support_min.py.source.txt','seen.add((q[c] - t) % N)','The score counts per-message residue support under an explicit progressive hypothesis.'),
       ('support_min.py.source.txt','pins[s] = pl.q[s]','The highlighted22/40-pin recovery selftests supply positions from the planted true key; this is not blind full-key recovery.'),
       ('iso_relax.py.source.txt','(s2[x] - s1[x]) % N == 7','The exporter uses two reference-gauge solves and a shift-by7 test; its general determinacy claim is not adopted.'),
       ('iso_relax.py.source.txt','cnt = Counter(det.values())','The exporter additionally drops duplicate exported positions; injectivity filtering does not establish actual plaintext alignments.')]
claims=[]
for file,needle,scope in specs:
    text=(HERE/file).read_text(encoding='utf-8');assert needle in text;at=text.index(needle);claims.append(dict(file=file,needle=needle,line=text[:at].count('\n')+1,sha256=sha(HERE/file),scope=scope))
def validate(c):assert sha(HERE/c['file'])==c['sha256'] and c['needle'] in (HERE/c['file']).read_text(encoding='utf-8').splitlines()[c['line']-1]
for c in claims:validate(c)
negative=0
for field,value in [('needle','DELIBERATELY_INVALID_N132'),('line',1),('sha256','0'*64)]:
    c=copy.deepcopy(claims[0]);c[field]=value
    try:validate(c)
    except AssertionError:negative+=1
    else:raise AssertionError('Damaged source claim accepted')
report=dict(experiment='N132',status='EXPLICIT_PROGRESSIVE_MODEL_AND_PIN_FILTER_SOURCE_ONLY',requests=8,web_successful_resources=3,web_failures=3,inert_HTTPS_successes=2,inert_HTML_bytes=sum(r['bytes'] for r in events),normalized_source_lines=652,claims=claims,negative_checks=negative,code_sha256=sha(__file__),inputs={f:sha(HERE/f) for f in ['PROTOCOL.md','open1.json','open2.json','open3.json','open4.json','fetch_code.py','requests.jsonl','extract.py','extraction.json']},source_chain='Null-H3x/Eyes only; docs and current main HTML not authenticated as a single immutable commit',scope='No foreign import/exec, source tests, corpus substitution, actual cipher fits/key/plaintext/language or global family exclusion/solution. Source language/mechanism/exclusion/sound-pin/global-optimum assertions are unvalidated hypotheses here.')
with (HERE/'report.json').open('x') as f:json.dump(report,f,indent=2)
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N131'
entry=['N132','Original Null-H3x progressive model and claimed sound-pin implementation source inspection','OBSERVED','8requests=3renderedresources3webfail2sameURLHTTPS200/795314HTMLbytes;ownregexvsHTMLParserJSONextraction652normalizedcodelines2files/hashbindings+4literalclaims3damagesPASS/noforeignexec. Explicitmodelc=C[(p+base_m+t)mod83],support_minmeanresiduecount(q(c)-t),annealwithpins. Highlighted22/40pinselftestsSUPPLYplantedtrueqpositions/notblindfullkeyrecovery. iso_relaxexportertworeference0/7solves/shift7thenunique-positionfilter;actualdetermination/soundpinsNOTvalidated. Unknownplaintextisomorphidentities/keyclass/naturallanguageexclusions/globaloptimality/broadGAKCTAKclaimsNOTinherited. ModeloverlapsN21/N30/N62underdifferentq/base/supportassumptions/notnewNoitamechanism. Mainmutable/cachedmixednotauthenticatedcommit/history/creator;tools.mdUNREAD. Noactualfits/sourcekey/meaning/solution/full1036unchanged. ReportSHA256'+sha(HERE/'report.json')+'.','experiments/nullhex_sources/RESULTS.md','Independently test pin-determinacy/identification logic or calibrate complete blind progressive recovery without inherited pins; not given-true-pin tests as blind recovery, gauge shifting as proof of forced coordinates, unvalidated plaintext alignments as observations or source global exclusions as local facts.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N132 explicit progressive source inspected; no imported pins/solver claims/solution.')
