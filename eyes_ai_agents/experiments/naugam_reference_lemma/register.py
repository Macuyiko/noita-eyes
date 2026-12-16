import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    a=json.loads((HERE/'audit.json').read_bytes());assert a['status']=='PASS'
    assert sha(HERE/'result.json')==a['result_sha256']
    assert sha(HERE/'check.py')==a['checker_sha256']
    r=json.loads((HERE/'result.json').read_bytes())
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt'
    before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N900,') and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest)
    assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N901','No-nonce reference-path protected-prefix transport lemma','OBSERVED',
         'Emit/swap(h,h+D)/RIGHT S, common arbitrary root, first unrestricted, body heads[0,K). Panel postnonce differs from root-rotated reference only by card-label interchange H/P. Until neither touched label has occurred, same input word/reference legality follows by induction. Distinct nonce H imply distinct partner P; shared prefix avoiding all H with distinct CT count<m forces at least one protected panel. ALL9 raw[1:3) and B6 raw[1:6) therefore forced reference paths without common-PT assumption. Full data/corpus.json1036/all exposed. Complete6488 n5K2/n7K3 allD/S 2/3nonce subsets identity/reverse relabelings depth4:204168 shared-prefix cases plus independent positions. Separate ALL120 five-card roots/alllabelpairs/alluntouchedc/allD/S:90000 one-step induction audits. Unguarded singlepanel/duplicate-H negative n5D2S1K2 nonce4 body1 panelhead0 referencehead2. No headerfree distinct-H indefinite-reference counter found within finite depth; no stronger theorem asserted. Exact source899000 full1036 replay/reference heads23,14,1,1,9; no keyrecovery/SAT/targetfit/native/language/solution. Arbitrary root proof distinct from relabeling replications. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_reference_lemma/RESULTS.md',
         'Use forced reference prefix in separately frozen encoding; preserve old physical keysets and prove auxiliary extension. Longer paths require protected-panel guards; native improvement/recovery untested. No repeated unchanged Painless run or unconditional long common plaintext.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row)
    after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest()
    newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N901',original_bytes_preserved=ledger.read_bytes().startswith(before),
                historical_csv_not_parsed_or_rewritten=True,previous_sha256=hashlib.sha256(before).hexdigest(),
                new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
