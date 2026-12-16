import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
assert old.splitlines()[-1].startswith(b'N884,')and not(HERE/'registration.json').exists()
m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert m and m.group(1).decode()==sha(old)
audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
for path,value in audit['hashes'].items():assert sha((ROOT/path).read_bytes())==value,path
row=['N885','Audited reusable root-binding nogoods in direct native Naugam DFS','UNRESOLVED',
 'NEW learningON only vsN884 samephysicalDFS/MRV/frontierHall/suffix/commonroot/ordinaryraw0/fixedfront/noPTties/gauge/hints. Reasons ONLYknownhead>=K orassignedcardatverifiedsuffix0; bindpaneldecodedprefix+target; first20k/context exactdedup/bindingindex/noeviction/sharing. Complete16230tinyrootsets ON/OFF equal;OFFnodecounts exactN884;16tiny partitiondisjointunion; ALLtinyreasonconsistentcompletions rejected. GuidedSEMANTICONLY true29/83paths survive30/84nodes; NOguideinunknownworkers. Exposed84800029D12S2K14train261reserve87 same16jobs30s1mcap60outer:UNKNOWN worker30.028768/whole30.349165/13602896nodes/9nodecaps5timecaps2emptyjobs.280000retainedreasons273007head6993suffix ALLindependentlytracked-prefixreplayed/truekeypreserved;4902428runtimehits COUNTERS notallhitproofs. Independent7421029fullsuffixentries+tiny/source/hashauditPASS4.544s. Unconstrained29!nogoodunionupper.0178161 NOTfeasiblekeymass/entropy/actual83. No budget/cache/order/seedretry;oldoff.166s/new30.029s notdemonstratedrecoverygain.83andactualUNRUN/full1036loadednotfit. Noactualkey/PT/language/compatibility/exclusion/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
 'experiments/naugam_origin_learning/RESULTS.md',
 'Different identifying structure or justified different inference with plantedgate; no unchangedlongerbinding-list/cache sweep, 280knogoodsasstrongkeycount/entropy, guidedpathasunknownrecovery, runtimehitcountasindependentlyreplayedproof, or UNKNOWNasfamilyexclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row)
new=old+buf.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
(HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
assert ledger.read_bytes()==old and manifest.read_bytes()==pins
for target,data in [(ledger,new),(manifest,newpins)]:
    staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
registration=dict(id='N885',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,
    previous_sha256=sha(old),new_sha256=sha(new),report_sha256=sha((HERE/'RESULTS.md').read_bytes()))
(HERE/'registration.json').write_text(json.dumps(registration,indent=2)+'\n');print(json.dumps(registration))
