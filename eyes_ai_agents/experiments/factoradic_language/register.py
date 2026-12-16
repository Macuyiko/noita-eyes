import csv
import hashlib
import io
from pathlib import Path
root=Path(__file__).resolve().parents[2];p=root/'ledger.csv';m=root/'SHA256SUMS.txt';before=p.read_bytes();pins=m.read_bytes();rows=list(csv.DictReader(io.StringIO(before.decode())));assert rows[-1]['id']=='N98'
entry=['N99','Fixed factoradic right-difference H2coset homophonic language decoding','OBSERVED',
 'NOCOHERENTPLAINTEXTunder4frozenen/fispace/lettermodels/all36actualbodiesinspected4108chars. ALL8calibrationPASS674-679/679train346-348/348suffix;EXACTN06numericalLM/resources/knownproseexposed,newkeys/carriers. H={I,W1rank80}/60rightcosets/fixedRcodec/noorientationorquotientsearch;shared60classmap679train348suffix/headerinitialhypothesis. Actualsuffix-4.944670/-4.069055/-4.193509/-3.762042;controls>=actual4/6/0/9of16. FispacefirstONLY0.001348natscharadvantage/gibberish/notlead/globalpvalue.16rawglobalcontrolsfixheaders+66/5/allrawpatterns/same4mode2mfitbudget.76fits608restarts152mproposalsallnormalexit/reaped2.738-4.208processs/no660kill/sum246.344notCPUwall.128delta+2realworkernegatives+8216sourcecells+608scalarCounterLM/key/control/split/selection/text/hashauditPASS12a46652. Abstractencoder120statesNOT83guarantee/decodingrelaxation;N100separatetotalitytestnotrepair. Noexclusion/historicalkey/language/solution.',
 'experiments/factoradic_language/RESULTS.md','Separately frozen complete83state carrier/key-validity coupling or independent construction evidence; not firstcontrolrank/fragments as meaning, source-selectedheaderpattern as semantics, unchanged80/60keys as decodedplaintext, or newquotient to rewriteN99success.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();h0=hashlib.sha256(before).hexdigest().encode();h1=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):
        assert line.startswith(h0+b'  ');line=h1+line[64:];count+=1
    updated.append(line)
assert count==1 and p.read_bytes()==before and m.read_bytes()==pins
p.write_bytes(after);m.write_bytes(b''.join(updated));print('N99registered;priorledgerbytes/nonledgerpins preserved.')
