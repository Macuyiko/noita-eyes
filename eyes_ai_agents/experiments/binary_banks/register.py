"""Reviewed N88/N89 append, keeping every prior ledger byte and other pin."""
import csv
import hashlib
import io
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2];ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt'
before=ledger.read_bytes();pins=manifest.read_bytes();rows=list(csv.DictReader(io.StringIO(before.decode())))
assert rows[-1]['id']=='N87'
entries=[['N88','Necessary same-bank and reuse-rank equations under fixed selector-word hypotheses','OBSERVED',
 '946actualprefix/all1036integrity/90suffixunused;83H:9forbiddenidentityobstructions74REALconsistent/no rationalcontradictions.ThreeUNPROVEN99pairselectorwindows merge82colors to15-17components;rank leaves1-3realfreedims notbinaryfeasibility.4exposedfullkeys+214tinycompatiblephysicalkeys/64fixtures+no-windowablationPASS;separateinverseownership/graph/denseFractionrank/sourceauditPASSa656e741. N80unaligned82free;N81plant1/2/3nullity1/8/2. No bank/key/order/S/letterfit/suffixscore/nativecalls/solution. Exactmodelconditional necessityonly notrecovery.',
 'experiments/bank_relations/RESULTS.md','Separately frozen exhaustive binary-bank feasibility/cap bound and calibrated unknown-center/order inference; real consistency is not a key, window hypotheses not ciphertext facts.'],
 ['N89','Exact binary bank feasibility and short parity certificates for three assumed selector words','OBSERVED',
 'CERTIFIEDexact-scopeOBSTRUCTION:shared83cardfixedinsertionemit-selected/remove/reinsert/reset+ordinaryfirsts+forbidcenter+ALL3specifiedN82selectorwordhypotheses impossible on946prefix.9Hidentityobstructions+74Hintegerparitycertificates2-4rows each evenLHSoddRHS;ZERO binarypartitions/UNKNOWNcenters. Alreadyindependentofcap26/order/plaintext.64tinybrutecolororacles/214physicalkeys+3N81truebankpartitionsretained2/64/2PASS;unalignedN80UNKNOWN82free>16notexcluded.Independentcompiler/echelon/integercertificateauditPASS22e45a54. Frozenrunwrotecomplete0.174sreportthenexit1emptymincosmeticprint;no rerun/failurepreserved. No key/order/letterfits/suffixscore/broadfamilyexclusion/solution;N82originalnativeflagunchanged.',
 'experiments/binary_banks/RESULTS.md','Distinct source-grounded model or independently justified changed window/identity/header policy with new calibration; do not retain these full assumptions as viable, exclude broader deck family, or rewrite conditional hypotheses as known plaintext.']]
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerows(entries);after=before+buf.getvalue().encode()
assert before.endswith(b'\n') and len(list(csv.DictReader(io.StringIO(after.decode()))))==len(rows)+2
old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Appended N88/N89; original ledger and other pins preserved.')
