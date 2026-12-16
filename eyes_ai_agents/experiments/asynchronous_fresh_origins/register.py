import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N877,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert pin and pin[1].decode()==sha(old)
    stream=io.StringIO(newline='');writer=csv.writer(stream,lineterminator='\r\n')
    writer.writerow(['N878','Independent fresh-prefix origin basins give cross-time stationary-head inequalities','OBSERVED',
        'MODEL-CONDITIONAL commonroot/emithead/swap h,h+D/rightS. Eachindividualprefix internallyunique; differenttargetlabels absentUNIONprefixes => hA[t]-tS !=hB[u]-uS. FixedstationaryF(x)=x+D: activefirst-emissionheads ininitialTslots; unseenU reversebasinsdisjoint. No sharedlabelordercondition/wordties/Kcap/window/univnodouble; noncefirstsameupdate allowed. RelatedN469origins/N805stationaryinverse notnewcipher. Exhaustn3/4/5 ALLD/S/allordereduniquepriorprefixes<=n-2/allfreshdistincttargets133016checks incl36384orderinversions; independentscalarbasin/clockfactorchecks PASS. Actualfull1036 yields2416symbolicinequalities187sametime(containsN876131)/2229crosstime,123orderinverted.16globalrenames invariant notnull/replications. Threecontrols refuteallowinginternalrepeat, targetseenOTHERprefix, or noncommutinggenericf/P, allcommonroot/noobservedadjdoubles. No nativefit/key/actualPTlanguage/mechanismexclusion/solution; raw0basedinclusive/fullsourcedhash. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/asynchronous_fresh_origins/RESULTS.md',
        'Validate shifted-head clauses with exact tiny feasible-key sets and paired planted recovery before actualfit; no broadf/P clockremoval, locallyfresh-only targets, fullkeycount from2416overlaps, or implicitdiscardingusedsourcecells.'])
    new=old+stream.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    p=HERE/'ledger_append.tmp';p.write_bytes(new);os.replace(p,ledger)
    p=HERE/'manifest_update.tmp';p.write_bytes(newpins);os.replace(p,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')
    print('REGISTERED N878')
if __name__=='__main__':main()
