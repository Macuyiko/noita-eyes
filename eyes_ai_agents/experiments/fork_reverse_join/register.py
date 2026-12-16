import csv,hashlib,io,json,sys
from pathlib import Path

D=Path(__file__).resolve().parent;R=D.parents[1];h=lambda b:hashlib.sha256(b).hexdigest()


def register(title,doc,claim,reopen):
    f=R/'ledger.csv';m=R/'SHA256SUMS.txt';b=f.read_bytes();manifest=m.read_bytes();old=h(b)+'  ledger.csv';assert manifest.count(old.encode())==1
    rows=list(csv.DictReader(io.StringIO(b.decode(),newline='')));path='experiments/fork_reverse_join/'+doc
    if any(x['evidence']==path for x in rows):return
    ident='N'+str(1+max(int(x['id'][1:]) for x in rows if x['id'].startswith('N') and x['id'][1:].isdigit()));s=io.StringIO(newline='');csv.writer(s,lineterminator='\r\n' if b'\r\n' in b else '\n').writerow([ident,title,'OBSERVED',claim,path,reopen]);assert f.read_bytes()==b and m.read_bytes()==manifest
    with f.open('ab') as fh:fh.write(s.getvalue().encode())
    m.write_bytes(manifest.replace(old.encode(),(h(f.read_bytes())+'  ledger.csv').encode()));print(ident,path)


if __name__=='__main__':
    register('Backward insertion and forward fork join closes W4/E5 Mongean conjunction','RESULTS.md','Full1036 exposed. Width37 stride+37 Mongean on zero; common raw21 fork, 13/12 private steps, identical heads on both 33-cell flanks and one extra W4 read. Independent 17/16 and 18/15 joins exhaust remaining3275, two full physical controls replay. Full 2^25 private grid also negative even without common 20-cell opening. No caps on target; independent native algorithms not proof-logged SAT. ChecksSHA256='+h((D/'checks.json').read_bytes()),'Different update/entry or evidence against a head-identity hypothesis. Not all shared-reset or letter-blind ciphers excluded.')
    if 'boundary' in sys.argv:
        lo,hi=json.loads((D/'boundary_audit.json').read_bytes())['bracket'];register('Physical cumulative reveal boundary for the W4 right word','BOUNDARY_RESULTS.md',f'Full E5[66:99) covariate, raw1 common deck, same 33 left heads, one inserted W4[67]. Exact prefix witness through {lo} right cells; full-grid exclusion by {hi} right cells. Corpus previously exposed. BoundaryAuditSHA256='+h((D/'boundary_audit.json').read_bytes()),'Positive key replay is compatibility only. Unknown intermediate cuts do not identify a unique wrong plaintext or rule.')
