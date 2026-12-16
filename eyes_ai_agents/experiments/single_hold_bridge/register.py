import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text())
assert a['status']=='PASS_INDEPENDENT_SINGLE_HOLD_BRIDGE_AND_TARGET_PROOF_BINDINGS' and a['report_sha256']==sha(P/'report.json') and a['producer_sha256']==sha(P/'run.py') and a['checker_sha256']==sha(P/'check.py') and r['protocol_sha256']==sha(P/'PROTOCOL.md') and r['sources_sha256']==sha(P/'sources.json.gz')
assert a['tiny_words']==106656 and a['known_key_cells']==84952 and a['target_certificate_tests_replayed_by_existing_independent_checkers']==980622 and a['damage_cases']==3 and r['actual_fits']==0
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N137'
entry=['N138','Exact local single-hold fixed-rotation model bridge to excluded cap26 reserve family','OBSERVED','LOCALcompletedmodel83=82active+1hold/outputA[p]-swapHold-rotateFIXED/allfirstordinary/commonANYreset/global<=26fixedselectorpositions IDENTICALtoD=[h]+A/swap-top-emit/reserverotate. Not sourcedcompleteArray/developerclue/general26lettercipher. ALL82leftstridesexplicitlyconjugatetoright0/1/2/41(count1/40/40/1;6724positionequalities). Prefix83labels>stride0/41bounds27/53;N45target598920+N47target381702exactproofsFRESHreplayedexistingindependentcheckerfunctions/alloldreporthashes-auditbindingschecked;oldpreflights-controls-fulldependencytreesNOTallrerun. ScopedexclusionTRANSFERonlyunchangedcap26/reset/header/fixedrotation;NOTArray/largeralphabets/variableupdates. Independent106656tinywords324768cells/fullstates/84952knownkeycells82strides/16576renamecells/3damagesPASS. No unknownkey-newsearch/actualfit/lettermap/plaintext/meaning/solution/full1036unchanged688prefix348unusedsuffix. AuditSHA256'+sha(P/'audit.json')+'.','experiments/single_hold_bridge/RESULTS.md','Distinct independently motivated construction/inference outside exact transported scope; not renamed duplicate single-hold search, cap/header/reset changes as rewritten success, incomplete Array as refuted, or narrow family exclusion as solved Eyes.']
b=io.StringIO(newline='');csv.writer(b,lineterminator='\r\n').writerow(entry);after=before+b.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N138 equivalence/proof replay recorded; actual puzzle unresolved.')
