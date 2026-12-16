import copy,csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
specs=[('open1.json','https://github.com/gummikana?tab=repositories','Repositories 29','Rendered repository inventory; names/descriptions are not cipher implementations.'),
       ('open1.json','https://www.kloonigames.com/blog/category/games','Word Solitaire','Rendered game descriptions; no usable Eyes construction statement located here.'),
       ('open2.json','https://www.kloonigames.com/blog/2019/08/','Early Access Release Date Trailer','Rendered Noita early-access announcement; no Eyes method supplied.'),
       ('open2.json','https://mastodon.gamedev.place/@PetriPurho','please enable JavaScript','App shell only; posts unread/UNKNOWN.'),
       ('open3.json','https://mastodon.gamedev.place/@PetriPurho.rss','Unsupported content-type: application/rss+xml','Tool could not render the feed; contents UNKNOWN.'),
       ('open3.json','https://petripurho.com/','11 card game','Rendered project/talk list; no usable cipher method located here.')]
claims=[]
for file,url,needle,scope in specs:
    text=read(HERE/file);assert isinstance(text,str) and url in text and needle in text
    claims.append(dict(file=file,url=url,needle=needle,scope=scope,rendered_sha256=sha(HERE/file)))
def validate(c):
    text=read(HERE/c['file']);assert sha(HERE/c['file'])==c['rendered_sha256'] and c['url'] in text and c['needle'] in text
for c in claims:validate(c)
negative=0
for field in ['needle','url','rendered_sha256']:
    c=copy.deepcopy(claims[0]);c[field]='DELIBERATELY_INVALID_124'
    try:validate(c)
    except AssertionError:negative+=1
    else:raise AssertionError('Invalid claim accepted')
search=read(HERE/'search.json');assert len(search['queries'])==4
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N123'
report=dict(experiment='N124',status='NO_USABLE_CONSTRUCTION_CONSTRAINT_LOCATED',searches=4,unique_open_attempts=6,rendered_pages=4,unread_unknown=2,unused_open_budget=2,claims=claims,negative_checks=negative,source_independence='Creator/project indexes and linked first-party pages, not independent Eyes-author confirmations. No account identity/commit authentication.',code_sha256=sha(__file__),inputs={f:sha(HERE/f) for f in ['PROTOCOL.md','search.json','open1.json','open2.json','open3.json']},scope='Rendered tool outputs, not raw HTTP bodies. No source execution/contact/cipher fit/key/plaintext/language/exclusion/solution. No global absence claim.')
with (HERE/'report.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
entry=['N124','Targeted creator cipher primary-source/index lookup','OBSERVED','Fourfrozenqueries/6uniqueopens/4rendered2UNKNOWN. PrimaryGitHub29repoinventory/Kloonigamesgamepage/2019Noitaannouncement/personalprojecttalklist:ZEROusableEyesconstraintlocated;notallsite-repos-historyabsence. MastodonJSshell/postsUNREAD;RSSunsupportedcontenttypeUNKNOWN/noTLS-authbypass. Names/game-cardinterestsNOTcipherimplementation/creatorhint. RenderedresponsesnotrawHTTP/commitauth;6literalURL/context/hashclaims+3damagedclaims checked/2openbudgetunused. Noactualfits/keys/meaning/language/exclusions/solution. ReportSHA256'+sha(HERE/'report.json')+'.','experiments/creator_cipher_sources/RESULTS.md','Concrete inspectable construction/mechanism evidence or substantively different inference; not project inventory or generic card-game interest as a Noita key/update rule, unread posts as negative evidence, or source-chain repetition as confirmation.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N124 source scope recorded, no construction constraint/solution.')
