import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
assert old.splitlines()[-1].startswith(b'N883,')and not(HERE/'registration.json').exists()
m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert m and m.group(1).decode()==sha(old)
audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
for path,value in audit['hashes'].items():assert sha((ROOT/path).read_bytes())==value,path
row=['N884','Direct lazy-root Naugam DFS with suffix viability and frontier Hall pruning','UNRESOLVED',
 'NEW nativefullphysicalrootDFS notCPmaster/CNF/score: assignrootorigins onlyforunknownfrontierlabels; assignedCTforcesexactstationaryswap; MRVlabeltie; distinctfrontierHall; one-cardfullsuffixviability/pruneassigned-and-candidateorigins. Commonroot/ordinaryraw0/fixedfront/noPTties/gauge/hints. Complete16230tinyphysicalperms equalDFS ON/OFF;16tinyfirstdomainpartitionsdisjointunioninclunusedcompletions. Independentstationaryrootsets/literalheadALLtiny+7421029fullsuffixentries/sourcekeys-inputs/code-DLLhash auditPASS. Exposed84800029D12S2K14 train261reserve87/16concurrentcontexts/firstdomainindexmod16/30s1mnodecap/job60outer. UNKNOWN worker.166255s/whole.485536s:14jobsNODECAPPED1000001entrieseach+2emptyexhausted=14000016nodes/noSAT; timeguardsNOTreached/no16sustainedCPUclaim. Capcheckentriesincluded; cannotclaimexhaustion. Full82700083D34S7 request/suffixpreparedsemanticONLY/no83search;actualfull1036loadednotfit. No retries/capretune/knownkeyhint/keyrecovery/reserveprediction/compatibility/exclusion/PTlanguage/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
 'experiments/naugam_origin_dfs/RESULTS.md',
 'Root-binding conflict learning from independently verified physical-prefix reasons or different identifying inference; no unchecked14mcountascoverage/exclusion, subsecondcapasprooflongerrecovery, 16contextsas16sustainedCPU, prepared83suffixasfit, or unchangedcap-order sweep.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row)
new=old+buf.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
(HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
assert ledger.read_bytes()==old and manifest.read_bytes()==pins
for target,data in [(ledger,new),(manifest,newpins)]:
    staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
registration=dict(id='N884',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,
    previous_sha256=sha(old),new_sha256=sha(new),report_sha256=sha((HERE/'RESULTS.md').read_bytes()))
(HERE/'registration.json').write_text(json.dumps(registration,indent=2)+'\n');print(json.dumps(registration))
