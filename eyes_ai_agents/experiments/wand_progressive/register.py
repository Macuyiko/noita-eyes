import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text())
assert a['status']=='PASS_WAND_ORDER_PROGRESSIVE_PROFILE_AND_FROZEN_TEXT_AUDIT' and a['report_sha256']==sha(P/'report.json') and a['producer_sha256']==sha(P/'run.py') and a['checker_sha256']==sha(P/'check.py') and a['readings_sha256']==sha(P/'actual_readings.txt') and a['fits']==144 and a['restart_profiles']==1152 and a['proposals']==288000000 and a['damage_cases']==3
assert [m['actual_beats_controls'] for m in a['summary']]==[16,5,16,8] and all(m['admitted'] for m in r['modes'].values())
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N144'
entry=['N145','Fixed wand-name source rank/inverse progressive homophonic language recovery','OBSERVED','NOCOHERENTPLAINTEXT/all8fullreadings72panels8288chars; selectedorders1/1/1/0foren_space/en_letters/fi_space/fi_letters, suffixbeats16controls16/5/16/8;rankNOTmeaning-pvalue-languageID. qN144casefoldrankORinversefixed/code=(qC-i)mod83/sharedF83/+1reset0/ordinaryfirst.8CONDITIONALcorrect-orderFplantsPASS95.4-100%suffix/new2-minpoolcarrier/no retry-coverageconditioning;blindWRONGdirectionselectionNOTcalibrated/nooriginalmechanicalkeyclaim. ALL144fits1152profiles288mproposalscomplete/8starts250kEACH/no600softtimeout.16globalrawcontrols preserveallrawstructure/bothorientationtransformsnon-equivalenttocoderename/samefamilybudget. IndependentALLsavedprofileTRAINscores144keyselections/sourceRNG16576codecells/68376codecpreflight/sanity/fulltext-constants-ranks/3damagesPASS;NOTallrejectedmoves/globalopt. N21unchanged/full1036retained688train348suffix/nohistoricalkey-language-mechanism/generalexclusion/solution. AuditSHA256'+sha(P/'audit.json')+'.','experiments/wand_progressive/RESULTS.md','Independent identifying evidence or newlyjustified model; not added word-sort/clock/header/seed variants, fragment repair or control rank as meaningful plaintext, conditional Fcalibration as blind family/key recovery or failed source-order recipe as all wand-list/cipher exclusion.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N145 no coherent reading recorded; source ordering/key and puzzle unresolved.')
