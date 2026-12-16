import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());b=r['bindings']
assert a['status']=='PASS_INDEPENDENT_ARRAY_SOURCE_ORACLES_AND_COMPLETE_BOUNDED_REPLAY' and a['report_sha256']==sha(P/'report.json') and a['producer_sha256']==sha(P/'run.py') and a['checker_sha256']==sha(P/'check.py') and b['protocol_sha256']==sha(P/'PROTOCOL.md')
assert len(r['results'])==1 and r['results'][0]['status']=='UNKNOWN' and r['results'][0]['reason']=='NODE_CAP' and r['results'][0]['q'] is None and a['full_search_nodes_replayed']==100000 and a['source_cells']==8288 and a['damage_cases']==3
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N138'
entry=['N139','Explicit rotating per-plaintext hold array joint symbolic unknown-initial-key recovery','OBSERVED','FIRSTfreshplantUNKNOWN_NODE_CAP100000nodes100049cells94437rejects/max16of688consumed/83prefixlabels. Only0.3363034worker0.4532914parentseconds/exit0reaped/NOT120walltimeout;2mcell120worker180parentcapsunreached. LocalNEWcompletion57active26holds/all83distinct/codep0..25emitA[p]-swapH[p]-rotateactiveleft1/commonANYreset/ordinaryfirst;partition-window-stepNOTsourcefacts/letters. Jointqraw-to-initialtoken/domainintersectionsacross9frontiers/injectiveDFS/firstwitnessfrozen;nonefound. IndependentoppositepositiontablesreplayALL100000nodes100049transitions/branchorder-counters-bestpath;32tiny3840keys16SAT16UNSAT/8288source-conjugatecells/zero-limitUNKNOWN/3damagesPASS. Remaining3original4conjugatefitsUNRUN/ZEROactualfits/full1036shape688prefix348suffix/no key-language-meaning-familyexclusion-solution. AuditSHA256'+sha(P/'audit.json')+'.','experiments/array_hold_recovery/RESULTS.md','Stronger initial-slot inference or independent construction evidence; any justified NEW budget study must preserve this frozen failure, not unfinished tree as exclusion, 0.336s as wall-time failure, partial16cells as fullkey or added Array assumptions as sourced.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N139 capped recovery failure recorded; Array hypothesis/puzzle unresolved.')
