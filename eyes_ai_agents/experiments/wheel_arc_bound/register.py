import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((HERE/'audit.json').read_text());r=json.loads((HERE/'report.json').read_text());assert a['status']=='PASS_EXACT_SCOPED_WHEEL_ARC_CERTIFICATES' and a['report_sha256']==sha(HERE/'report.json') and a['code_sha256']==sha(HERE/'check.py')
actual=[v for v in r['results'] if v['case']=='actual'];assert len(actual)==2 and all(v['search']['found_target'] and v['search']['lower_bound']==38 for v in actual)
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N125'
entry=['N126','Exact numeric83 input114 Wadsworth next-occurrence arc cap37 certificate','OBSERVED','EXACTconditionalexclusion:688prefixforces38ringPOSITIONclique/703rawarcinequalities;full1036diagnosticalso38/edges6224,6429. ONLYnumericincreasing83output/input114<=37chars/sharedreset/ordinaryfirstcells/OBSERVEDmoves<=83. Notarbitraryoutputorder/moves>83/independentpanelphases/generalwheel-languageexclusion. N125literalringmaxgap66/sourceoutputascii32STILLUNREAD/not83fact. All16globalpatterncontrolsBOTHscopesalso38/notpvalue;all114commoninputphasegaugestransport. IndependentALL34graphs23902paircerts160284rotations+4646tinyphysical13938cells/128brutemaxgraphoracles/16freshGIVENkeyplants16576cells/3damagesPASS. No blindkeyrecovery/LM/actualplaintext/solution;all1036retained/zero-basedheaderinclusivehalfopen/retrospective. AuditSHA256'+sha(HERE/'audit.json')+'.','experiments/wheel_arc_bound/RESULTS.md','Independent output ordering/long-move/reset evidence or distinct calibrated inference; not larger clique search, changed alphabet/header/phase after evaluation or numeric114 conditional exclusion as all Wadsworth rejection.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N126 exact scoped contradiction recorded; no general exclusion/solution.')
