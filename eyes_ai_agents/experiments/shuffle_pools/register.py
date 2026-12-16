import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N119'
a=json.loads((OUT/'audit.json').read_text());r=json.loads((OUT/'report.json').read_text());assert a['status']=='PASS' and r['graphs_run']==4 and len(r['unrun_controls'])==64 and all(not v['complete'] and v['conclusion']=='UNKNOWN_INCOMPLETE' for v in a['summary'])
assert a['counts']['nodes']==800000 and a['counts']['valid_partial_pools']==302428 and len(a['negative_checks'])==4
entry=['N120','Per-round reshuffled homophone-pool complete-family/dual capability','OBSERVED',
'ALL4actualscopesUNKNOWN_NODECAP200000EACH;validpartialpools70397/81767/70398/79866forh0prefix/full,h1prefix/full. NOcompletefamily/maxpoolupper/dual/partition/letters/exclusion.64equivalentglobalcontrolscopesUNRUNpercompletiongate. Predeclared200kDFS+<=3403fixedpairprechecks/10s;6.145/4.293/6.214/4.384s/noextraenum/cover/LP/retry. Modelstaticdisjointpools/singletonsANYsize/reshuffleeveryfullround/arbitraryinitialpartial;N119fixedcycleexclusionnotapplicable. Preflight20515words551111poolchecks860580hereditary8191binary/2capnegatives/16freshknownsources16504cells11799subsets57alloweddoubles. Independent800000tree nodes302428validpartialsets/all20515tinybagautomata+minpartition/fullknownsource+4damagedphase/maxpool/dual/treechecksPASS. PartialmaximaNEVERupperbounds/globalrenamingsinvariantNOTstatisticalnegatives/retrospective/full1036retained/688or679prefix348reserved. Noactualkey/plaintext/language/mechanism/solution. AuditSHA256'+hashlib.sha256((OUT/'audit.json').read_bytes()).hexdigest()+'.',
'experiments/shuffle_pools/RESULTS.md','Separately justified complete-family proof/cover witness or identifying construction evidence; not a larger nodecap as rewritten success, partial maxima as exclusion or individually valid pools as plaintext/compatible full key.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins;ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N120 incomplete family searches recorded as UNKNOWN only.')
