"""Append individual experiment reports without replacing existing ledger work."""
import csv,hashlib,io,json,sys
from pathlib import Path

D=Path(__file__).resolve().parent;ROOT=D.parents[1];h=lambda b:hashlib.sha256(b).hexdigest()

def add(title,report,scope,revisit):
    f=ROOT/'ledger.csv';m=ROOT/'SHA256SUMS.txt';b=f.read_bytes();manifest=m.read_bytes();old=h(b);assert manifest.count((old+'  ledger.csv').encode())==1
    entries=list(csv.DictReader(io.StringIO(b.decode(),newline='')));path='experiments/fork_physical/'+report
    if any(e['evidence']==path for e in entries):return
    key='N'+str(1+max(int(r['id'][1:]) for r in entries if r['id'][0]=='N' and r['id'][1:].isdigit()));buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n' if b'\r\n' in b else '\n').writerow([key,title,'OBSERVED',scope,path,revisit]);after=b+buf.getvalue().encode();assert f.read_bytes()==b and m.read_bytes()==manifest
    with f.open('ab') as stream:stream.write(after[len(b):])
    m.write_bytes(manifest.replace((old+'  ledger.csv').encode(),(h(after)+'  ledger.csv').encode()));print(key,path)

if __name__=='__main__':
    add('Exact physical replay of W4/E5 from a single fork deck','FORK_RESULTS.md','Full1036 loaded, common arbitrary raw21 chart, width37 stride37 Mongean. Of 82084 private mask pairs 63668 physically fit all 33 left shared heads, 42160 fit insertion and E5 continuation. All 81 legal individual W4[68] labels witnessed; final history counts exact in native enumeration. Two matched plants and full rename. ResultSHA256='+h((D/'result.json').read_bytes()),'Require earlier shared opening or genuinely joint output forecasts.')
    add('Raw-1 common deck retains all 81 first-partner possibilities','OPENING_RESULTS.md','Full1036 loaded. Add actual shared 20-body-cell opening via reverse transport. 20969 Eyes tape pairs physically extend; 20763 rejected and 428 capped among 42160. Saved raw1 deck witnesses for every one of the 81 individually allowed W4[68] labels, including 8. 560 primary per-label replays in independent position audit. No joint right W4 fit asserted here. AuditSHA256='+h((D/'audit.json').read_bytes()),'Only additional constraints or joint outcomes can separate this first-label ensemble. UNKNOWNs not negatives.')
    if len(sys.argv)>1:
        add('Joint W4/E5 right-flank test under the fixed common-reset Mongean rule','RESULTS.md',sys.argv[1]+' AuditSHA256='+h((D/'joint_audit.json').read_bytes()),'Only the exact framing, single fixed rule and shared-selector policy tested. Do not identify a fitted key as plaintext or count truncated searches as exclusions.')
