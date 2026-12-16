import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];sha=lambda b:hashlib.sha256(b).hexdigest()
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';old=ledger.read_bytes();pins=manifest.read_bytes()
assert old.splitlines()[-1].startswith(b'N888,')and not(HERE/'registration.json').exists()
m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',pins);assert m and m.group(1).decode()==sha(old)
audit=json.loads((HERE/'audit.json').read_bytes());result=json.loads((HERE/'result.json').read_bytes());assert audit['status']=='PASS'
for path,value in audit['hashes'].items():assert sha((ROOT/path).read_bytes())==value,path
keys={}
for rec in result['cases']:
    b=json.dumps(rec['key'],separators=(',',':')).encode();keys[sha(b)]=rec['key']
(HERE/'key_manifest.json').write_text(json.dumps(dict(serialization='UTF8 compact JSON list',keys=keys),indent=2)+'\n')
row=['N889','Nested common input-head-word cores from shared post-header ciphertext prefixes','OBSERVED',
 'NEW N874/N875modelconditional EXTENSION notindependentCTsignal: commonroot/uniqueCards/emitathead/swaph,h+D/rightS/ordinaryfirst/RdisjointR+delta. DistinctfirstCT; sharedfollowingCTword avoidsfirstlabels =>nestednonempty subsets shareENTIREheadword, lose<=1perNEWlabelaftersecond, ZEROonrepeatedlabel. Size>=max1,m-distinct+1. ActualB6 W2E3W3E4W4E5 raw1:4/1:5/1:6 =>>=4/3/2samewholeword nested; membershipUNIDENTIFIED/notarbitrarynamedPTpair. 267220fullsharedprefixcases incl93944repeats/964configs n7/9/11/13 allrelevantD/S/frontK/groups3..6/tworoots/depth5; producerrotated+greedy vsstationary+exhaustivesubsets allfulltrace digests agree/2premise-negativecontrolsPASS. Producer2.331s/audit3.331s180guards/nocaps. Generalproof notall83!enumeration. Full1036actualloaded symbolic5groups3newwholewordgroups/noactualroot/head/SATfit/holdout/pvalue/PTlanguage/compatibility/exclusion/solution. AuditSHA256='+sha((HERE/'audit.json').read_bytes()),
 'experiments/naugam_prefix_core/RESULTS.md',
 'Encode existential WHOLEword/nestedsurvivor channels preservingcomplete tinykeysets, matchedlonger-opening control then calibratednativefit; no namedpair/equalitypolicy/nonce/midmessageisomorph extension, overlappingboundsasreplications, or semanticproofasacceleration/decryption.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row)
new=old+buf.getvalue().encode();newpins=pins[:m.start(1)]+sha(new).encode()+pins[m.end(1):]
(HERE/'ledger_before.bin').write_bytes(old);(HERE/'manifest_before.bin').write_bytes(pins)
assert ledger.read_bytes()==old and manifest.read_bytes()==pins
for target,data in [(ledger,new),(manifest,newpins)]:
    temp=HERE/(target.name+'.staged');temp.write_bytes(data);os.replace(temp,target)
reg=dict(id='N889',original_bytes_preserved=ledger.read_bytes().startswith(old),historical_csv_not_parsed_or_rewritten=True,
    previous_sha256=sha(old),new_sha256=sha(new),post_audit_document_hashes={name:sha((HERE/name).read_bytes())for name in ['RESULTS.md','THEOREM.md','key_manifest.json']})
(HERE/'registration.json').write_text(json.dumps(reg,indent=2)+'\n');print(json.dumps(reg))
