import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
    assert old.rstrip().splitlines()[-1].startswith(b'N875,')
    pin=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert pin and pin[1].decode()==sha(old)
    stream=io.StringIO(newline='');writer=csv.writer(stream,lineterminator='\r\n')
    writer.writerow(['N876','Fresh-output collision invariant for head swaps and shared shuffle','OBSERVED',
        'MODEL-CONDITIONAL commonroot/uniqueIDs/emitA[h]/swap h,f(h)/sharedfixedpositionP. At differing positions at leastone card alreadyemitted in eitherpanel; ifBOTH nextCT fresh, invariantpreserved => freshdifferentCT requiresdifferentheads. IncludesNaugam/allK/arbitraryR/full-domainnoncefirstsameupdate; NO universalnodouble/wordties/contiguouswindow. NotgeneralGAK/free9decks/input-dependentP. Exhaustn3/n4 ALLrelativeperms/seen/freshheads/partnermaps/postperms:255states655headpairs153253swaptransitions3647454postchecks, independentposition-collision/symmetryaudit. Full1036actual36alignedpairs freshfrontier raw6..12 yields131headinequalities(36initial95later), includesall18A3-vsB6 pairs at3/4/5 (54). Explicitprefix/frontiercerts no continuation/replacementcorpus.16bijectivelabelrenames invariant NOTindependentnull/pvalue. Boundaryn9D8S2R026 words6002/2022 CT6764/2765: afterREUSE6,new4/5samehead2, preservescommonroot/univnodouble/noCTdoubles => cannotextendpastreuse. No nativefit/key/actualPTlanguage/mechanismexclusion/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
        'experiments/fresh_output_invariant/RESULTS.md',
        'Calibrated redundant fresh-head clauses on validated physical encoder or further proved inference; no assumedfresh restart afterreuse, inequalitiesasplaintextdecoding, generalGAK claim, or131overlappingconstraintsasstatisticalreplications.'])
    new=old+stream.getvalue().encode();newpins=pins[:pin.start(1)]+sha(new).encode()+pins[pin.end(1):]
    (HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
    assert ledger.read_bytes()==old and manifest.read_bytes()==pins
    p=HERE/'ledger_append.tmp';p.write_bytes(new);os.replace(p,ledger)
    p=HERE/'manifest_update.tmp';p.write_bytes(newpins);os.replace(p,manifest)
    (HERE/'registration.json').write_text(json.dumps(dict(old_ledger_sha256=sha(old),new_ledger_sha256=sha(new),original_bytes_preserved=True,historical_csv_not_parsed_or_rewritten=True),indent=2)+'\n')
    print('REGISTERED N876')
if __name__=='__main__':main()
