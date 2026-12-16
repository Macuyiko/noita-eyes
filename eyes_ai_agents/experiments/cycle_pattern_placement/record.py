import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and not check['source_recovery_gate'] and check['actual_fits']==0
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N354' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('N188IV-commonreset-cap30 arbitraryreserve model unchanged/TRUEu+TRUEcyclelengthsSUPPLIED/notfullEyesdecoder. '
       'NEWjointbitmaskpatternplacement/allremainingdomains-slotHall/on-the-flyemptycyclesymmetryBRANCHONLY/norestrictedHall-domainbug. '
       'Fresh354001-2 fullnine-shapes/no conditioning; cycles1-1-14-31-35 and2-6-17-57;2split-token-controls354201-2/same100mtests100kstates30ssoft. '
       'ALL4UNKNOWN/noincumbent/sourcebothTEST_CAP100m at22.257-24.106s/control0SOFT_TIME30.005s81.742462m/control1TEST_CAP23.199s; allnormalexit0/terminal/no retries. '
       'SourcegateFAIL/noactualjobs-fits-suffixpredictions-charactertranslation;79860Hallchecks68404cutsNOTrecovery-or-exclusion. '
       'IndependentALL93140closedsubtrees checked/72unclosedstates unresolved/48tinyexhaustive33SAT15UNSAT/zero-test-statecaps/twocorruptcertnegatives/2054inversepositionknownphysicalcells/hashPASS. '
       'ControlsretainIV-splittokencountsnotallrawmotifs/onerealizationper-source/notnull-or-pvalue; suppliedkeysnotrecovered. '
       'Solefull1036shape-hashonly/679prefix348reserve/raw0basedheaderinclusivehalfopen/t=rawpos-1/preexposed/noPTlanguage-historicalkey-mechanism-solution. '
       'InputsSHA256='+check['inputs_sha256']+' CheckSHA256='+hashlib.sha256((P/'check.json').read_bytes()).hexdigest())
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N354','Direct arbitrary-cycle pattern placement with all-domain Hall recovery capability','UNRESOLVED',scope,'experiments/cycle_pattern_placement/RESULTS.md','Independent identifying construction or substantially different information/recovery; not more unchanged placement time/starts/cycle variants, pruning counts as recovery, or UNKNOWN as exclusion'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N354')
