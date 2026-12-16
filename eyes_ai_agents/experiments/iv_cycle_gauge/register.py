import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_CYCLE_GAUGE_AUDIT' and a['cases']==28962 and a['native_calls']==a['actual_fits']==0
assert a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py')
old=(ROOT/'ledger.csv').read_bytes();rows=list(csv.DictReader(io.StringIO(old.decode())))
assert rows[-1]['id']=='N211' and not any(r['id']=='N212' for r in rows)
scope=('VALIDATIONONLY N211SUPPLIEDcanonicalR q-S coordinategauge: hR=Rh/qprime=hq/Sprime=hS preservesALLtimes membership; percycleminimumtoken-at-first+equal-lengthcyclesorderedalwayspossible. '
       'Independentexplicit-slotmap vsrotatedtokenword ALL28962cases(m1..5 ALLpartitions-ALLq-ALLS/t0..2m)/2noncommute-untransportedSnegativesPASS. '
       'Exactjointinput-key-outputreceipt bbbfc5ad0835cbaa76b6cff69358431d8e7ae86aff618cbb21aadf8cad03bc79. '
       'N211knowncyclegauges2448/26432duplicates NOTspeedclaim; no newCNF/nativefit/recoveredkey/cycle-inference/targetscore. '
       'Nativecalls0/actualfits0/corpusUNUSEDunchanged/preexposed/modelindicesNOTciphertextpositions/priorfailedgatesunchanged/no language-meaning-solution/exclusion. AuditSHA256'+sha(P/'audit.json')+'.')
row=['N212','Exact canonical cycle-coordinate gauge preservation','OBSERVED',scope,'experiments/iv_cycle_gauge/RESULTS.md',
     'Separately validated symmetry-breaking encoding and fresh native recovery, or identifying construction evidence; not gauge equivalence as key recovery, supplied cycle types as Eyes facts, duplicate counts as speedup or prior timeouts rescued.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);new=old+buf.getvalue().encode()
manifest=ROOT/'SHA256SUMS.txt';before=manifest.read_bytes();lines=before.splitlines(keepends=True);ix=[i for i,l in enumerate(lines) if l.rstrip().endswith(b'  ledger.csv')];assert len(ix)==1;i=ix[0]
assert lines[i].startswith(hashlib.sha256(old).hexdigest().encode()+b'  ')
(ROOT/'ledger.csv').write_bytes(new);lines[i]=hashlib.sha256(new).hexdigest().encode()+lines[i][64:];manifest.write_bytes(b''.join(lines))
assert new.startswith(old) and all(x==y for j,(x,y) in enumerate(zip(before.splitlines(keepends=True),lines)) if j!=i)
receipt=dict(status='REGISTER_N212_CYCLE_GAUGE_VALIDATION',terminal_outcomes_observed=dict(producer=0,independent_checker=0),ledger_prefix_bytes=len(old),ledger_prefix_sha256=hashlib.sha256(old).hexdigest(),ledger_sha256=sha(ROOT/'ledger.csv'),artifacts={p.name:sha(p) for p in P.iterdir() if p.is_file() and p.name!='registration_receipt.json'})
(P/'registration_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print('Registered N212',len(rows)+1,sha(P/'audit.json'))
