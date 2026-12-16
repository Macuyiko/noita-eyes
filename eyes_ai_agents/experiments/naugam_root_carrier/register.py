import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt'
old=ledger.read_bytes();pins=manifest.read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest()
assert old.splitlines()[-1].startswith(b'N881,') and not(HERE/'registration.json').exists()
m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins)
assert m and m.group(1).decode()==sha(old)
audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
for path,value in audit['hashes'].items():assert sha((ROOT/path).read_bytes())==value,path
row=['N882','Anchored root-origin carrier recurrence for fresh Naugam prefixes','OBSERVED',
 'NEW directroot/head channel fromN878basin argument notindependentCTsignal. Model emitA[h]/swap h,h+D/rightS/unitD/gcd1/arbitraryroot; uniquepriorCT/unseentarget. carrier[q]=root[q]ifUNSEEN elsecarrier[q+D] uniqueanchored => carrier[h-tS]=CTt NECESSARY notexactlocation. Exhaustn3..7 ALLunitD/S/alluniqueprefixesthroughn-1/everyfreshhead605932checks physicalproducer vsstationaryfirstexit independentPASS.44smallanchoredsystems8624assignments inclunanchoredboundary; allseencycle nsolutions/notused. Actualfull1036 symbolic112queries stopsraw12/12/12/16/12/18/10/10/10; exposedN880control114knownroot/trajectoryPASS/fulltrace independentlyreplayed. n3D1S0 words011 CT002 refutesafterrepeatfresh2; extraexample disprovesexactlocation. Initialrecursionmissedfinalprefixboundary correctedBOTH beforeledger/initialretained382984->605932/noactualselectionchange. Separate180sguardsproducer.583s/audit.308s. No nativeSAT/actualroot/PT/hints/wordties/recovery/holdout/compatibility/exclusion/language/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
 'experiments/naugam_root_carrier/RESULTS.md',
 'PreservephysicalCNF appendrootcarrier channels, complete tinykeysets/fullknownvaluation then fixedplantedrecoverygate before actualfit; no afterrepeat restart/unanchoredfixedpoints/D0nonunit scopecreep, semanticsasacceleration, or112queriesasindependentstatisticalsupport.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row)
new=old+buf.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
(HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
assert ledger.read_bytes()==old and manifest.read_bytes()==pins
for target,data in [(ledger,new),(manifest,newpins)]:
    temp=HERE/(target.name+'.staged');temp.write_bytes(data);os.replace(temp,target)
record=dict(id='N882',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,previous_sha256=sha(old),new_sha256=sha(new))
(HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
