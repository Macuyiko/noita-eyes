import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text())
assert a['status']=='PASS_INSTALLED_BOUNDED_83ENTRY_WAND_LIST_SOURCE' and a['report_sha256']==sha(P/'report.json') and a['producer_sha256']==sha(P/'run.py') and a['checker_sha256']==sha(P/'check.py') and r['bindings']['protocol_sha256']==sha(P/'PROTOCOL.md') and a['identical_distinct83entry_tables']==3 and a['selected_members']==32 and a['uninspected_eligible_members']==28 and a['damage_cases']==3
assert all(sha(P/m['cache_file'])==m['sha256'] for m in r['members']) and r['actual_fits']==0 and r['cipher_key'] is None
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N143'
entry=['N144','Installed procedural-wand exact83entry gun_names ordered source table verification','OBSERVED','THREEidentical83distinctASCIIgun_names literals/nonalphabetic/casefoldranknonidentity/listSHA0f90db18bc3a752edf8812c3dfd6c470479a3936a97d0fd2a72e15ebd5a37410. MainLua312table/717nameprefixCOMMENTED;better122/531andutilities9/58notlinecommented/runtimepathNOTexecuted. First32of60eligibleLuapaths396249bytes/28UNINSPECTED/fourthcopyclaimunconfirmed-notrefuted/notallgame83tables. InstalledWAKc95a0c01...matchesN114unsignedlocalprovenance/notoriginalbuild-chronology-creatorauth. Independentsequential14745index/all32memberbytes3caches/strictliteralcounts-order/pairwiseranks/sourcecontexts/3mutantsPASS. RankisSOURCEdescriptorNOTcipherkey;duplicatesONEchain/genericMystery-SecretnotEyeslinks. No targetscoring/LM-keyfit/anagram/hashseed/meaning/solution/full1036unchanged. AuditSHA256'+sha(P/'audit.json')+'.','experiments/wand_name_table/RESULTS.md','Separately frozen predictive mechanism/recovery/control test for a specific ordering hypothesis or construction evidence; not83count as key, sorting/acrostic variants selected by targetscore, comments as activecalls, threecopies as independentconfirmations or bounded installedsource as originalauthorauthentication.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N144 installed83-entry source ordering recorded; no cipher key or solution claimed.')
