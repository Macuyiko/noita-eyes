import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text())
assert a['status']=='PASS_DIRECT_SUPPORT_CONDITIONAL_AUDIT' and not a['source_gate_passed']
assert a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py')
old=(ROOT/'ledger.csv').read_bytes();rows=list(csv.DictReader(io.StringIO(old.decode('utf-8'))))
assert rows[-1]['id']=='N207' and not any(r['id']=='N208' for r in rows)
scope=('N188IV-cap30 model unchanged/TRUEuSUPPLIED unknownG-A/newDIRECTexactrequired-support objective+capped-countK16-8-4-2-1 integer smoothing/all3321image-swapneighbors/oneinit/32movesperstage/120sentrysafety. '
       'Fresh208001-2+relatedglobals208101-2 ALLFAIL supports74-74-76-76 vs30/suffix327-327-322-322of348; controls78-77/337-331. '
       'All6ALLstagesLOCALMIN/no move-timecap/no retry/231batches767151neighbors/201moves/34.857662fitSecs. '
       'Independentcycle-coordinate EVERYscore-move-tie-stop-selection +2054knownphysical/4074selectedprefixcells/64tiny320stages153smallperms/4damagesPASS. '
       'Frozenpostfittruth30support scoresBETTERthanselected atALL5stages/ALL4views=>knownbetterwitnessNOTfound/no global-optimum claim. '
       'Globalsidenticalindexedinputs/invarianceNOTreplications; split-token controls notallrawcontexts; widesupport suffixNOTcharacteraccuracy. '
       'ALLactualfitsUNRUN/solefull1036shapeonly/679body+9IVprefix348suffixoutsidefitter/preexposed/no key-language-meaning-solution/arbitraryreserveexclusion. AuditSHA256'+sha(P/'audit.json')+'.')
row=['N208','Direct small-support reserve-permutation image-swap capability','OBSERVED',scope,
     'experiments/iv_direct_support/RESULTS.md',
     'Substantively coordinated whole-assignment/cycle inference with fresh calibrated prediction or identifying construction evidence; not more unchanged strict descent at certified local minima, wide-support suffix as accuracy, supplied-head tests as joint recovery or failed search as model exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row)
new=old+buf.getvalue().encode();assert new.startswith(old)
manifest=ROOT/'SHA256SUMS.txt';before=manifest.read_bytes();lines=before.splitlines(keepends=True)
ix=[i for i,l in enumerate(lines) if l.rstrip().endswith(b'  ledger.csv')];assert len(ix)==1;i=ix[0]
assert lines[i].startswith(hashlib.sha256(old).hexdigest().encode()+b'  ')
(ROOT/'ledger.csv').write_bytes(new);lines[i]=hashlib.sha256(new).hexdigest().encode()+lines[i][64:];manifest.write_bytes(b''.join(lines))
assert all(x==y for j,(x,y) in enumerate(zip(before.splitlines(keepends=True),lines)) if j!=i)
receipt={'status':'REGISTER_N208_FAILED_CONDITIONAL_CAPABILITY','terminal_outcomes_observed':{'producer':0,'independent_checker':0},
         'ledger_prefix_bytes':len(old),'ledger_prefix_sha256':hashlib.sha256(old).hexdigest(),'ledger_sha256':sha(ROOT/'ledger.csv'),
         'only_manifest_pin_changed':'ledger.csv','artifacts':{p.name:sha(p) for p in P.iterdir() if p.is_file() and p.name!='registration_receipt.json'}}
(P/'registration_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'entries':len(rows)+1,'audit_sha256':sha(P/'audit.json')}))
