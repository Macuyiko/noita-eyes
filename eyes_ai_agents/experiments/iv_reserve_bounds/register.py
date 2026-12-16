import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_IV_RESERVE_BOUNDS_AUDIT' and a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py')
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N182'
scope='NEWscopeIV-first/common83reset/non-top<=30selectors/swap-topTHENfixedreserve82stride. Tokenownership=N174conditionalcodec/positionq(x)+a*t mod82 proved; q NOT absorbed into staticF. All83heads actual679prefixhave82tokens=>stride0requires82/stride41>=41/excludedONLYthismodel. Other80stridesUNKNOWN:class1lower13..14/class2lower11..13. Sameall16N182jointcontrols+globalview/no target-specificsignal-pvalue. Independent161668tiny485004cells/32suppliedknownkeys32864body/122508stride-headbranches/11952conditionalcontrolpanels/3damagesPASS;notblindqrecovery-search. All82strides40unitsconjugacychecked/classes1-2-41-0 NOT allnonzeroequiv. Full1036loaded/679prefix348suffixunusedbounds/fullstreamhashesonly/b=fullpos-1/previouslyexposed. No mechanism-historicalkey-language-plaintext-solution/generalexclusion. AuditSHA256'+sha(P/'audit.json')+'.'
row=['N183','IV-swap rotating-reserve token reduction and necessary capacity bounds','OBSERVED',scope,'experiments/iv_reserve_bounds/RESULTS.md','Separately calibrated joint q/support placement for surviving stride1/2 classes, or identifying evidence; not necessary-bound UNKNOWN as compatibility, old ordinary-first cap26 proofs as newscope, or supplied key replay as blind recovery.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N183: scoped stride0/41 exclusions; 80 strides UNKNOWN.')
