import csv,hashlib,io,json
from pathlib import Path

D=Path(__file__).resolve().parent;ROOT=D.parents[1];H=lambda b:hashlib.sha256(b).hexdigest()

def add(title,doc,summary,revisit):
    f=ROOT/'ledger.csv';m=ROOT/'SHA256SUMS.txt';before=f.read_bytes();manifest=m.read_bytes();old=H(before)+'  ledger.csv';assert manifest.count(old.encode())==1;rows=list(csv.DictReader(io.StringIO(before.decode(),newline='')));evidence='experiments/fork_read_exception/'+doc
    if any(x['evidence']==evidence for x in rows):return
    ident='N'+str(1+max(int(x['id'][1:]) for x in rows if x['id'][0]=='N' and x['id'][1:].isdigit()));s=io.StringIO(newline='');csv.writer(s,lineterminator='\r\n' if b'\r\n' in before else '\n').writerow([ident,title,'OBSERVED',summary,evidence,revisit]);assert f.read_bytes()==before and m.read_bytes()==manifest
    with f.open('ab') as fh:fh.write(s.getvalue().encode())
    m.write_bytes(manifest.replace(old.encode(),(H(f.read_bytes())+'  ledger.csv').encode()));print(ident,evidence)

if __name__=='__main__':
    h=H((D/'extended.json').read_bytes());add('Single ordinary-head repair and disjoint W4 right-word conflicts','RESULTS.md','Full1036 exposed. Raw1 common reset width37 stride37 zero Mongean. Different ordinary heads at W4 raw74/E5 raw72 yield zero full keys; even all first seven W4 reads masked leaves last26 incompatible with exact head ties. Both full 2^25 grids complete, two physically repaired plants and identical rename verdicts. Independent late-only split rejects all 82084 N1182 tapes. AuditSHA256='+h,'At least one disagreement in each disjoint interval only if updates remain synchronized. No plaintext or general cipher exclusion.')
    add('All single trigger-changing right-word disagreements under common-reset Mongean','SWITCH_RESULTS.md','Full1036 exposed. One fixed slot shared by A and G; distinct post-read landing sets; N1187 prefix obstruction. Only raw W4 sites 68/69/70 remain for one asymmetric trigger and all 14 phase cases complete negative. 28 branch-specific plant replays. Together with ordinary repair excludes <=1 right-head disagreement for stated fixed model with all left ties. AuditSHA256='+h,'Two or more head differences or a distinct mapping/update/reset changes the question. This does not count actual plaintext differences.')
    if (D/'SHAPE_RESULTS.md').exists():
        j=json.loads((D/'shape_audit.json').read_bytes());add('Pure right update synchrony with independently readable ordinary W4/E5 heads','SHAPE_RESULTS.md',f'Width37 stride37 Mongean common raw1, exact left heads. Search shares only right trigger flags. Matched plants physically recovered; remaining Eyes histories {j["remaining"]}. See exact statuses; caps not exclusions. ShapeAuditSHA256='+H((D/'shape_audit.json').read_bytes()),'Frozen schedule reconstruction or a physical recovery/exclusion test beyond the remaining capped histories.')
