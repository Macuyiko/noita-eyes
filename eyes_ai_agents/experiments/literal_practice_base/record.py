import csv,hashlib,io,re
from pathlib import Path
root=Path(__file__).resolve().parents[2]
p=root/'ledger.csv';old=p.read_bytes()
assert not any(r['id']=='N341' for r in csv.DictReader(io.StringIO(old.decode())))
row=['N341','Literal public practice shuffle with EN37 homophonic selector readout','UNRESOLVED',
     'Fixed F(i)=3i+78 mod83/identity reset/raw0 external; 82 selectors to EN37 extension NOT N09 <=42 original practice retry. Full1036/body1027/prefix679/reserve348/all actual preexposed. Two fresh plants348-347of348; actual-control all18 complete strings2054chars incoherent; reserve -5.181282 vs -5.027152 perchar/no plaintext. Four fits8starts250k each/all32 complete/frozen before reserve/no variants. Same N242 raw-structure control/not selector-histogram null/no pvalue. Independent inverse-position codec16432fixturecells/source-carriers/fullbody/32retainedmap scalar scores/freezes PASS; shared LM tables/not global optimum or trajectories. Explicit source helper fetched after fits confirmed frozen formula/no changes. First checker exact scalar-vs-native selection failed preserved; rounding-tie correction <=1e-6/selected retained map only/no fit change/native tie order unverified. No historical creator-key-language claim/general family exclusion. ResultSHA256=b83447f5dfc9a81f2908042130fe1519e17343e64728d681cd6a78c8eef0675c',
     'experiments/literal_practice_base/RESULTS.md',
     'New independently justified mechanism or recovery; not nearby base/reset/header/language sweeps or isolated fitted words as cribs']
s=io.StringIO(newline='');csv.writer(s,lineterminator='\n').writerow(row);p.write_bytes(old+s.getvalue().encode())
m=root/'SHA256SUMS.txt';b=m.read_bytes();updated,n=re.subn(rb'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(p.read_bytes()).hexdigest().encode()+rb'\1',b);assert n==1;m.write_bytes(updated)
print('Recorded N341; old ledger bytes preserved.')
