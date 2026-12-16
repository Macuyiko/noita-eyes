"""Append one scoped record, preserving old ledger bytes and all other pins."""
import csv
import hashlib
import io
import json
from pathlib import Path

P=Path(__file__).resolve().parent
ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
audit=json.loads((P/'audit.json').read_text())
assert audit['status']=='PASS_AFFINE_BASE_CLOSURE_AUDIT' and audit['actual_both_framings_excluded']
assert audit['report_sha256']==sha(P/'report.json') and audit['checker_sha256']==sha(P/'check.py')
old=(ROOT/'ledger.csv').read_bytes()
rows=list(csv.DictReader(io.StringIO(old.decode('utf-8'))))
assert rows[-1]['id']=='N206' and not any(r['id']=='N207' for r in rows)
scope=('ExactconditionalNO<=30selectors for ANY hidden-position conjugate affineF83base/commonarbitrary83reset/base-before-one-top-swap; BOTHordinary-first andfreeIV-swap-first. '
       'All6806partition84involutions/6642longoutput/80fixedoutput: prefix83labels>62/71reachability; BOTHprefixes gaps2..32force31selectors; fixedoutput exactreset-order-conjugacy=>N187a1/a2auditedcontradictions. '
       'Independent5896tinyinverseBFS/6806classes/64freshsupplied-keyviews66304cells/41080convertedstates/4damagesPASS. '
       'Samejoint0-joint1-global controlsALLexcluded/BOTHframings/no statisticalsignal; priorN40-N183-N187bindings+668proofhashes+664auditedrootlinks checked/NOTnewmillion-nodeaudit. '
       'Solefull1036/688ordinary-or679body+9IV/348suffixunused/preexposed/no plaintextalignment-key-language-meaning-solution/generalcipherexclusion. AuditSHA256'+sha(P/'audit.json')+'.')
row=['N207','Affine-conjugate arbitrary-reset single-top-swap base structural closure','OBSERVED',scope,
     'experiments/affine_base_closure/RESULTS.md',
     'A genuinely different base/update/reset/support model or identifying construction evidence; not more search in this excluded cap30 family, all affine ciphers excluded, prior timeouts rescued or same rejected controls as a target-specific signal.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row)
new=old+buf.getvalue().encode('utf-8')
assert new.startswith(old)
manifest_path=ROOT/'SHA256SUMS.txt'; original=manifest_path.read_bytes()
lines=original.splitlines(keepends=True);matches=[i for i,l in enumerate(lines) if l.rstrip().endswith(b'  ledger.csv')]
assert len(matches)==1
old_digest=hashlib.sha256(old).hexdigest().encode()
idx=matches[0];assert lines[idx].startswith(old_digest+b'  ')
(ROOT/'ledger.csv').write_bytes(new)
lines[idx]=hashlib.sha256(new).hexdigest().encode()+lines[idx][64:]
manifest_path.write_bytes(b''.join(lines))
assert all(a==b for i,(a,b) in enumerate(zip(original.splitlines(keepends=True),lines)) if i!=idx)
receipt={'status':'REGISTER_N207_STRUCTURAL_CLOSURE','terminal_outcomes_observed':{'producer':0,'independent_checker':0},
         'ledger_prefix_sha256':hashlib.sha256(old).hexdigest(),'ledger_prefix_bytes':len(old),
         'ledger_sha256':sha(ROOT/'ledger.csv'),'only_manifest_pin_changed':'ledger.csv',
         'artifacts':{p.name:sha(p) for p in P.iterdir() if p.name!='registration_receipt.json' and p.is_file()}}
(P/'registration_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'entries':len(rows)+1,'audit_sha256':sha(P/'audit.json')}))
