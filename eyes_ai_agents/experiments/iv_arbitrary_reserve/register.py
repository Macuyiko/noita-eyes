import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_IV_ARBITRARY_RESERVE_VALIDATION' and a['report_sha256']==sha(P/'report.json') and a['checker_sha256']==sha(P/'check.py') and a['actual_fit_calls']==a['native_solver_calls']==0 and a['damage_cases']==5
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N187'
scope='VALIDATIONONLY NEWIV-framing/cap30/common83reset/non-topemit-swapTHENARBITRARYreserveR/allcyclepartitions. u/G=q^-1Rq/A=q^-1S conditionalexactreduction G^t(token)inA/canonicalphysicalinverse; M[t+1,x]=M[t,G(x)]=>sumM[t]=|A|ALLtimes. N49ordinary-firstanalogousknown/N50failedrecoveryUNCHANGED/notnewcipherfact. Independent31468tiny94404cells1204matricesincempty/32fresh188001..032+32relatedglobalviews65728bodycells/coverage72..82UNCONDITIONED/5damagesPASS/bothproducer-checkerexit0. No nativecalls-CNF-unknownkeyrecovery-actual/controlfit-feasibility-exclusion-language-meaning-solution. Full1036solecorpus/83headsownershiphashONLY/future679prefix348suffixnotfit/b=fullpos-1/preexposed. ExactsuppliedC-R-S+u-G-Ahashesbound. AuditSHA256'+sha(P/'audit.json')+'.'
row=['N188','Arbitrary-reserve IV membership equivalence and all-time conservation validation','OBSERVED',scope,'experiments/iv_arbitrary_reserve/RESULTS.md','Separately validated conservation-strengthened encoding/runtime and fresh unknown-key decision gate before target fits; not supplied keys as recovered, conservation as observed ciphertext signal, N50 timeout as exclusion or more narrow cycle-type negatives without broader assessment.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N188: broader IV-permutation semantics validated; no key search or exclusion.')
