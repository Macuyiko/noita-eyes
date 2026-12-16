import csv,hashlib,io,json,os,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    a=json.loads((HERE/'audit.json').read_bytes());r=json.loads((HERE/'result.json').read_bytes())
    assert a['status']=='PASS'and sha(HERE/'result.json')==a['result_sha256']and sha(HERE/'check.py')==a['checker_sha256']
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    ledger=ROOT/'ledger.csv';pins=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();manifest=pins.read_bytes()
    assert before.splitlines()[-1].startswith(b'N902,')and not(HERE/'registration.json').exists()
    m=re.search(rb'(?m)^([0-9a-f]{64})(  ledger\.csv\r?$)',manifest);assert m and m.group(1).decode()==hashlib.sha256(before).hexdigest()
    row=['N903','Counterexample to indefinite no-nonce reference legality for distinct nonce messages','OBSERVED',
         'NEWstronger universal claim false, not N901protectedlemma/cipher exclusion/N902invalidity. n7D1RIGHTS2K3 identityroot nonceheads0/2 partners1/3; legalcommonbody[5,4,3,5,4,6,5,1,6,3,1,3,4] avoidsBOTHdistinctnonceH. Lastinput1/2bothlegal but no-nonce reference head4outsideK3; firstfailure body12/raw13; universalnodouble delta3 satisfied. Independent stationary replay allheads/emissions/earliestfailure/protectedprefix/source8990005stepcontrol/ungroupednegative PASS. SmallBFS10674edges144configs; state/depthcaps so not shortest/globalenumeration. Separately exact83D33S8K41 beam64depth40: NOcounterexample300015edges4noncepairs/3depthcaps/198892discards; 15edge batchedoverrun disclosed; no exact83strongerlegality theorem ORcounterexample inferred. No retries/fits/native/keyrecovery/PTlanguage/solution. Fullsolecorpus1036hash/allpreviouslyexposed/raw0basedheaderinclusivehalfopen. AuditSHA256='+sha(HERE/'audit.json'),
         'experiments/naugam_reference_limit/RESULTS.md',
         'Do not impose arbitrary long reference paths from a general theorem; exact83case needs own proof/guard/conditional premise. Change identifying attack rather than unchanged N902recovery.']
    stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\r\n').writerow(row)
    after=before+stream.getvalue().encode();newhash=hashlib.sha256(after).hexdigest();newpins=manifest[:m.start(1)]+newhash.encode()+manifest[m.end(1):]
    (HERE/'ledger_before.bin').write_bytes(before);(HERE/'manifest_before.bin').write_bytes(manifest)
    assert ledger.read_bytes()==before and pins.read_bytes()==manifest
    for target,data in [(ledger,after),(pins,newpins)]:
        staged=HERE/(target.name+'.staged');staged.write_bytes(data);os.replace(staged,target)
    record=dict(id='N903',original_bytes_preserved=ledger.read_bytes().startswith(before),historical_csv_not_parsed_or_rewritten=True,
                previous_sha256=hashlib.sha256(before).hexdigest(),new_sha256=newhash,report_sha256=sha(HERE/'RESULTS.md'))
    (HERE/'registration.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record))
if __name__=='__main__':main()
