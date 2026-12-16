import csv
import hashlib
import io
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;root=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
r=json.loads((HERE/'results/parser_resolution.json').read_text());assert sha(HERE/'check.py')==r['original_checker_sha256'] and sha(HERE/'check_resolved.py')==r['resolved_checker_sha256'] and sha(HERE/'resolve_check.py')==r['resolver_sha256'];old=(HERE/'check.py').read_text();assert old.count(r['exact_old'])==1 and old.replace(r['exact_old'],r['exact_new'])==(HERE/'check_resolved.py').read_text();a=json.loads((HERE/'results/audit.json').read_text());assert a['status']=='PASS' and a['checker_sha256']==r['resolved_checker_sha256'] and a['report_sha256']==sha(HERE/'results/report.json')
with (HERE/'results/bindings.json').open('x',encoding='utf-8') as f:json.dump(dict(hashes={p:sha(HERE/p) for p in ['PROTOCOL.md','run.py','check.py','FAILURES.md','resolve_check.py','check_resolved.py','RESULTS.md','register.py','results/report.json','results/audit.json','results/parser_resolution.json']},original_checker_failed=True,resolved_scope='CSV positional aliases only; exact model/results/source normalization unchanged.'),f,indent=2)
p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N111'
entry=['N112','Whole English game-field crib exclusion by initial-key-independent endpoint repeat ranks','OBSERVED',
 'EXACTNARROWforANY83initialMTF/MTBdeck+fixedrankchar map/63sameN16wholefields3norm2headerhyp:only4lengthmatchesALLprefix rankconflict W2bookdesc02h0r4{38,50}e/s;W1sameh1r3{25,48}a/e;E5musich1r15{19,36}n/m;E5s_bspaceh1r15samepointsn/y. Onepanelcribnotall9sourceassignment;firsteventsunconstrained/noqseed/languagefit.3402actualpairs+16FULLrawrenamings=57834/invariantzerostatisticalseparation.81662tinybothendpointphysicaltraces/16plants16504cells/48cases3840MATCH12864UNKNOWN0WRONGforecasts/3realmutantsPASSb7312e17. OriginalcheckerEXIT1duplicateemptyCSVheaderslostkeysPRESERVED;exactparser-onlyresolvedchecker/receipt/modelreportunchanged. Full1036retained/source2023pinnotgamebuild/0.677s/noHTTP/key/meaning/solution;noothertexts/languages/familyexclusion.',
 'experiments/rank_book_source/RESULTS.md','Independently justified different source/encoding or actual identifying clue; not cropped fields/retuned normalizers to rewrite outcome, equalrank conditional source constraints as plaintext observations, or invariant controls as significance.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins;p.write_bytes(after);m.write_bytes(b''.join(updated));print('N112 registered; original parser failure and narrow scope preserved.')
