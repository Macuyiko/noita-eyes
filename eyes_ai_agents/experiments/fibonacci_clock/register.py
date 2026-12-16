import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text())
assert a['status']=='PASS_ALL_PRIMERS_PANEL_OFFSET_INVARIANT_CERTIFICATES' and a['report_sha256']==sha(P/'report.json') and a['producer_sha256']==sha(P/'run.py') and a['checker_sha256']==sha(P/'check.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['certificates_sha256']==sha(P/'certificates.json.gz') and r['sources_sha256']==sha(P/'sources.json.gz')
assert a['actual_counts']=={'REJECT_HALL':3,'REJECT_EMPTY':6886} and a['actual_survivors']==[] and a['primer_certificates_checked']==117113 and a['positive_full_cells']==33152 and a['damage_cases']==3
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N140'
entry=['N141','All mod83 Fibonacci two-primer clocks arbitrary panel offsets and contiguous-window cap41','OBSERVED','EXCLUDEDALL6889primers/6886emptydomains3HallforANYsharedq83/arbitrarypanelbeta/pinCONTIGwindow<=41/sharedclockreset/ordinaryfirst. Onepanelrejectionrefutesseedindependentbeta;separatematchingRELAXATIONnotsharedkey. SourceN132abstractGromarklead/modulus-recurrence-windowLOCALhypotheses/notwholeGromark. Nonzeroclocksperiod168(matrixM168I/all15properdivisorM^d-Iinvertible);zero1,41nonzerocycles=>outsideN62<=83notrewritten. Commonconstantforcingealreadycoveredk=x+e/beta-e. IndependentALL117113certs17equivalentscreens(6889actual)/96000tinyq960000panelphases/22separate-notsharedcases/32fresh33152sourcecells22016prefixslots/152forcingfixtures/3damagesPASS. RawrenamingsNOTstatnegatives/independentsamples. No key-nativefit-language-meaning/generalclock-arbitrarysupportexclusion/solution/full1036unchanged688prefix348unusedsuffix. AuditSHA256'+sha(P/'audit.json')+'.','experiments/fibonacci_clock/RESULTS.md','Independently motivated different support/clock/construction evidence; not unchanged family search, broader arbitrary-support/Gromark exclusion, period168 as Noita mechanism, separate panel matchings as common key or cap/header/reset retuning as rescued result.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N141 finite scoped Fibonacci exclusion recorded; actual puzzle unresolved.')
