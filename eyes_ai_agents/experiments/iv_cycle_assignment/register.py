import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text())
assert a['status']=='PASS_ORACLE_CYCLE_ASSIGNMENT_AUDIT' and not a['source_gate_passed'] and a['preflight_ordering_limitation']
assert a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py')
old=(ROOT/'ledger.csv').read_bytes();rows=list(csv.DictReader(io.StringIO(old.decode('utf-8'))))
assert rows[-1]['id']=='N208' and not any(r['id']=='N209' for r in rows)
scope=('N188IV-cap30 unchanged/ORACLETRUEu+TRUEcyclelengthsSUPPLIED/unknownq-S/NEWexactfull82x82assignment alternates exact30mask/8x50each/NumPy2.5.4SciPy1.18.1. '
       'Fresh209001-2+globals209101-2 ALLFAIL prefixerrors75-75-133-133/679 vs0; requiredsupport58-58-72-72/suffix239-239-166-166of348. '
       'Controls159-157errors/support79-79/suffix132-131. ALL2400iterationsFINISHED/1.527435fitSecs/no120scondition/retry/suffixselection; knowntruth0errors348suffix. '
       'Independentoccurrencetensor/cycleoffset ALLcosts/INTEGERDUALS eachassignment/masks-descent-seeds-selection+2054knownphysical6162selectedfullDECODEDoff-mask/32tinyoracles48cost160tinyiterations/4damagesPASS. '
       'PREFLIGHTORDERGAP:16tinytracesgenerated+descentcheckedBEFOREfits but fulloptimality-mask-selection audit firstAFTERfits/preserved/notgate-rescue. '
       'Globalsidenticalindexedstates/invarianceNOTreplications/controlsnotallrawcontexts/no statisticalsignal. '
       'ALLactualfitsUNRUN/full1036shapehashonly/679body+9IVprefix348suffixoutsidefitter/preexposed/no literalkey-language-meaning-solution/arbitraryreserveexclusion. AuditSHA256'+sha(P/'audit.json')+'.')
row=['N209','Supplied cycle-partition whole-assignment ordering/support capability','OBSERVED',scope,
     'experiments/iv_cycle_assignment/RESULTS.md',
     'Genuinely joint ordering/support inference with fresh calibrated prediction and complete preflight ordering, or identifying construction evidence; not fixed-mask optimality as joint recovery, supplied cycles as observed Eyes structure, extra unchanged alternations or failures as exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row)
new=old+buf.getvalue().encode();assert new.startswith(old)
manifest=ROOT/'SHA256SUMS.txt';before=manifest.read_bytes();lines=before.splitlines(keepends=True);ix=[i for i,l in enumerate(lines) if l.rstrip().endswith(b'  ledger.csv')];assert len(ix)==1;i=ix[0]
assert lines[i].startswith(hashlib.sha256(old).hexdigest().encode()+b'  ')
(ROOT/'ledger.csv').write_bytes(new);lines[i]=hashlib.sha256(new).hexdigest().encode()+lines[i][64:];manifest.write_bytes(b''.join(lines))
assert all(x==y for j,(x,y) in enumerate(zip(before.splitlines(keepends=True),lines)) if j!=i)
receipt={'status':'REGISTER_N209_FAILED_CYCLE_ORACLE_CAPABILITY','terminal_outcomes_observed':{'producer':0,'independent_checker':0,'pre_registration_baseline_verify':0},
         'ledger_prefix_bytes':len(old),'ledger_prefix_sha256':hashlib.sha256(old).hexdigest(),'ledger_sha256':sha(ROOT/'ledger.csv'),
         'only_manifest_pin_changed':'ledger.csv','artifacts':{p.name:sha(p) for p in P.iterdir() if p.is_file() and p.name!='registration_receipt.json'}}
(P/'registration_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({'status':receipt['status'],'entries':len(rows)+1,'audit_sha256':sha(P/'audit.json')}))
