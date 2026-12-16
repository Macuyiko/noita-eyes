"""Receipt/context audit only; no remote instructions or cipher code executed."""
import copy,csv,hashlib,io,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8'))
specs=[
 ('open1.json','https://www.reddit.com/r/noita/comments/1vtc1ou/we_solved_the_eye_messages_the_answer_is_42/','In reality I don’t think this is the real answer','Original author disclaims the headline as a real answer; no decoder supplied in the inspected post.','reddit42'),
 ('open1.json','https://github.com/mvelzel/eye-vibe','It does not claim a plaintext.','Repository self-report, not proof of global solution status.','mvelzel'),
 ('open1.json','https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/main/README.md',"It doesn't claim to have solved anything",'Workbench self-report; its broad cipher exclusions are not imported.','hansborr'),
 ('open1.json','https://github.com/GarethLowe/Noita-Eyes','7 Commits','Previously known repository root; no new mechanism/ref authenticated in this lookup.','gareth'),
 ('open2.json','https://github.com/mvelzel/eye-vibe/blob/main/docs/working-set/current-state.md','unsolved; no validated plaintext or complete body decoder.','Snapshot states no solution; promoted header/state interpretations remain external hypotheses here.','mvelzel'),
 ('open2.json','https://github.com/mvelzel/eye-vibe/blob/main/docs/working-set/next-actions.md','Holdswap/deck state machine','Named proposal pointer only; remote next-action instructions were not adopted.','mvelzel'),
 ('open3.json','https://github.com/mvelzel/eye-vibe/blob/main/docs/working-set/evidence-map.md','public-noita-eyes-proposal-census-2026-07-30.md','Index locates a specific source assessment; not independent confirmation.','mvelzel'),
 ('open4.json','https://github.com/mvelzel/eye-vibe/blob/main/docs/public-noita-eyes-proposal-census-2026-07-30.md','not a decoder','Community census assessments were read, not locally replayed or adopted as exclusions.','mvelzel'),
 ('open5.json','https://github.com/mvelzel/eye-vibe/blob/main/docs/wide-net-screen-results-2026-07-30.md','does not specify output timing','Secondary Holdswap assessment leaves a complete original transition unresolved.','mvelzel'),
 ('open5.json','https://github.com/mvelzel/eye-vibe/blob/main/docs/wide-net-screen-results-2026-07-30.md','Null-H3x/Eyes','Named repository lead, primary contents UNOPENED under the exhausted budget.','mvelzel'),
]
def segment(file,url):
    text=read(HERE/file);assert isinstance(text,str)
    candidates=[s for s in re.split(r'\n-{20,}\n',text) if s.strip() and url in s.strip().splitlines()[0]]
    assert len(candidates)==1,(file,url,len(candidates));return candidates[0]
claims=[]
for file,url,needle,scope,chain in specs:
    text=segment(file,url);at=text.index(needle);claims.append(dict(file=file,url=url,needle=needle,context=text[max(0,at-180):at+len(needle)+180],scope=scope,source_chain=chain,rendered_sha256=sha(HERE/file)))
def validate(c):
    assert sha(HERE/c['file'])==c['rendered_sha256'];text=segment(c['file'],c['url']);at=text.index(c['needle']);assert c['context']==text[max(0,at-180):at+len(c['needle'])+180]
for c in claims:validate(c)
negative=0
for field,value in [('needle','DELIBERATELY_INVALID_N131'),('url','https://invalid.invalid/not-the-source'),('rendered_sha256','0'*64)]:
    c=copy.deepcopy(claims[0]);c[field]=value
    try:validate(c)
    except (AssertionError,ValueError):negative+=1
    else:raise AssertionError('Changed source claim accepted')
files=['PROTOCOL.md','search.json']+[f'open{i}.json' for i in range(1,6)]
report=dict(experiment='N131',status='NO_VERIFIED_DECODER_OR_COMPLETE_NEW_MECHANISM_LOCATED',search_queries=4,unique_URL_open_attempts=10,additional_find_commands=1,source_chains=sorted(set(c['source_chain'] for c in claims)),claims=claims,negative_checks=negative,inputs={f:sha(HERE/f) for f in files},code_sha256=sha(__file__),new_pointers=[dict(name='Holdswap Array',primary_content='UNRESOLVED',scope='Secondary description lacks complete transition; no model fit/exclusion.'),dict(name='Null-H3x/Eyes',primary_content='UNOPENED',scope='Repository name from a secondary technical census, not a decoder/authorship claim.')],scope='Bounded rendered-source inspection only, not global current unsolved proof, authenticated dates/commits/identities, semantic result replication or statistical confirmation. No cipher fits, source code execution/contact, plaintext/key/language/family exclusion/solution.')
with (HERE/'report.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2,ensure_ascii=False)
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N130'
entry=['N131','Current public solution claim and distinct mechanism source triage','OBSERVED','Fourfrozenqueries/10uniqueURLopenattempts+1cachedfind/budgetexhausted. Reddit42headlineauthorDISCLAIMSrealanswer/nofulldecoder. mvelzel+hansborrworkbenchselfreportsNOPLAINTEXT;Garethknownroot/noauthenticatednewref-mechanism. Headerlocale-statepromotions/frequency/Ghidra/globalexclusionsNOTinherited;remoteinstructionsNOTadopted/nohistorylogloaded. SecondaryHoldswapArraydescriptionINCOMPLETE/nooriginaltransition;Null-H3x/EyesNAMEDONLY/primaryUNOPENED. Sixrenderedresponsecaches/notrawHTTP-commit-dateauth;10URLliteralcontext/hashclaims4sourcechains(not10confirmations)+3damageschecked. Noactualfits/sourceexec/contact/crib/key/language/meaning/familyexclusion/solution;notglobalcurrentunsolvedproof/full1036unchanged. ReportSHA256'+sha(HERE/'report.json')+'.','experiments/current_solution_sources/RESULTS.md','Inspect a concrete original transition/decoder or independent construction evidence with new scope; not joke headlines or repository selflabels as solutions, promoted header theories as local facts, source-chain repetition as confirmation or the bounded search as global absence.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N131 bounded public-source triage recorded; no verified decoder/global absence claim.')
