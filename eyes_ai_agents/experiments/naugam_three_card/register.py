import csv,hashlib,io,json,os,re
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt'
old=ledger.read_bytes();pins=manifest.read_bytes()
assert old.splitlines()[-1].startswith(b'N880,')
assert not(HERE/'registration.json').exists()
sha=lambda b:hashlib.sha256(b).hexdigest()
m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins)
assert m and m.group(1).decode()==sha(old)
audit=json.loads((HERE/'audit.json').read_bytes());assert audit['status']=='PASS'
for path,value in audit['hashes'].items():assert sha((ROOT/path).read_bytes())==value,path
row=['N881','Full-trace three-card Naugam necessary projection at unresolved D34S7',
 'OBSERVED',
 'Originalp83D34rightS7K41 fixedfront/commonroot BEFOREraw0/full1036/noPTties/hints/nonce. NEW onefrequency-selected triple/input IDtiebreak/no sweep; tracks3positions/wildother80, exactperrow backDP/commonrootintersection, relaxesprefixsharing. Actuallabels5/13/60 retains257764of551286; exposed827000control70/53/76 retains413649/true root/all1036knownstates.222tinycases allD/S p5/p7/smallK plus3tracked-double negativesPASS. IndependentC literalheadenumeration compares EVERYstate/EVERY1036layer/root/padding eachinput bitexact; separateaudit physicalcontrol/hash/repeatalllayersPASS. Python6.346/5.783s actual/control;C2.036/2.269s.300schecks enforced/planned900swholeprocessguardOMITTED/allterminalunder20s/no partialresult. Allinputs exposed/no holdout/likelihood/keyentropy/keyrecovery/compatibility/exclusion/PTlanguage/solution. Differentarity+parameter fromN827; no globaldominance overits prefixHalltest. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
 'experiments/naugam_three_card/RESULTS.md',
 'Identity-retaining or cross-card root coupling with exact calibration; no unmotivatedalltriples sweep, unchangedSATretry, supportasphysicalkey, countasindependentprobability, or setting/family exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row)
new=old+buf.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
(HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
assert ledger.read_bytes()==old and manifest.read_bytes()==pins
tmp=HERE/'ledger_staged.bin';tmp.write_bytes(new);os.replace(tmp,ledger)
tmp=HERE/'manifest_staged.bin';tmp.write_bytes(newpins);os.replace(tmp,manifest)
record=dict(id='N881',original_bytes_preserved=ledger.read_bytes().startswith(old),
historical_csv_not_parsed_or_rewritten=True,previous_sha256=sha(old),new_sha256=sha(new))
(HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
