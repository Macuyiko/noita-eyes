import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt'
before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N115'
r=json.loads((OUT/'final_report.json').read_text());a=json.loads((OUT/'audit.json').read_text());reuse=json.loads((OUT/'audit_reuse_receipt.json').read_text())
assert r['status']=='COMPLETED_NO_PLAINTEXT_LEAD' and r['performed_fits']==59 and len(r['unrun'])==17
assert a['status']=='PASS' and reuse['status']=='PASS' and reuse['audit_sha256']==hashlib.sha256((OUT/'audit.json').read_bytes()).hexdigest() and len(reuse['reused_case_audits'])==59
assert [r['modes'][m]['controls_at_least_actual'] for m in ['en_space','fi_space','fi_letters']]==[0,5,5] and r['controls_at_least_actual_max_mode_margin']==5
entry=['N116','Frozen N113 GPU seeded-rank target and matched-control evaluation','OBSERVED',
'NOplaintextlead/ALL3completeactualreadingsincoherent.59fits=8calibration+3x17target/control/17EnglishletterUNRUNafterN113gate. Englishspace0/16controls>=actualsuffix-4.580555(range-5.259368..-4.886478);Finnishspace5/16suffix-4.372819;Finnishletters5/16suffix-3.701805;frozenMAXmodeconstantmargin5/16>=actual. Differentselected42542/0,3351/0,10664/1notrecoveredq.2x50kEVERY130271validq+256x8x250k/equalbudget/globalrawrenamingspreserveALLmotifs/numericpriorfixed.788993600000proposals62418662856accepted/2460.304processseconds/range36.609..50.854/ALLexit0reaped/no1200or1500timeout. Independent15296544FULLsavedmapprofiles5167869literalrankcells/59casehashreuse/3damagedsummarychecksPASS;notallrejectedmoves/globalopt. Corpusall1036/679prefix348suffix/retrospective/exposedresourcefamily/17bitPM83draw+MTF+header+FhypothesesNOTsourcefacts/nofamily-languageexclusion/key/meaning/solution. AuditSHA256'+hashlib.sha256((OUT/'audit.json').read_bytes()).hexdigest()+'. FinalreportSHA256'+hashlib.sha256((OUT/'final_report.json').read_bytes()).hexdigest()+'.',
'experiments/seed_profile_gpu/RESULTS.md','Separately justified construction evidence or substantively different calibrated scope/inference; not more pool/seeds/time to repair these fixed readings, English-only control rank as global significance, or a fitted candidate as historical key.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins;ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N116 complete fixed campaign recorded; no plaintext/solution claim.')
