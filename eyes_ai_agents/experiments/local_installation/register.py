import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt'
before=ledger.read_bytes();pins=manifest.read_bytes();rows=list(csv.DictReader(io.StringIO(before.decode())));assert rows[-1]['id']=='N112'
cal=ROOT/'experiments/seed_profile_gpu/results/calibration_audit.json';audit=HERE/'audit.json';assert json.loads(audit.read_text())['status']=='PASS'
c=json.loads(cal.read_text());assert [d['correct'] for d in c['details']]==[[679,348],[679,348],[62,32],[679,347],[677,345],[678,347],[675,344],[671,344]]
assert c['coverage']==dict(literal_rank_cells=700728,full_profile_scores=1904454)
entries=[['N113','GPU independent full-seed profile recovery calibration','OBSERVED',
'8freshplants7PASS/exactprivateqonall7;en_space679/679+348/348BOTH;fi_space677+345,678+347;fi_letters675+344,671+344. en_lettersplant0FAIL62+32/trueqscreenrank566outsidefrozen256;plant1PASS679+347=>modeNOTadmitted/noextra-pool/retry/notfamilyexclusion. NEWperq2x50kthen256x8x250kmapoptimizer/CUDAFP64;notN111failedalternationrewrite. PhaseA26624CPUtraceproposalchecks/max5.46e-12;independent8caseaudit700728literalrankcells1904454FULLsavedmapprofiles/seed+warm+selectionbindings. Resources/proseexposed/freshN113key+carrier/all1036retained679prefix348suffix. Fixed3modeactual+16controlphaseONGOING/notfinaltargetclaim;Englishincoherent/fullcampaigncomparisonwillbeseparateledgerentry. NoNoitakey/meaning/solution. CalibrationauditSHA256'+hashlib.sha256(cal.read_bytes()).hexdigest()+'.',
'experiments/seed_profile_gpu/CALIBRATION.md','Complete already-frozen target/control phase unchanged and audit; not larger pool/retries after failed English-letter recovery or synthetic recovery as Noita mechanism proof.'],
['N114','Bounded read-only local Steam Noita archive provenance inspection','OBSERVED',
'LocalUNSIGNEDmetadataNoitabuild17130612/depot881101manifest1707227655636660075/version9dbd52ce;NOTpristine/historicalbuildauth. WAK42467033bytesSHA256c95a0c01/14745indexentries/own256synthetic768malformedparsergates/independentALLindex+4memberbytes+3mutantsPASS. 150N11rawLEpairs+lowhexscan:ONLYterminal[140,0]twoPNGoccurrences/notEyestable;2namescriptsrevealevil-eyecomponent/bookspawnlogicnotcipher.1webquery3opens2rendered1UNKNOWN;primarylibraryformatonly/noforeign/gameexec. Noexe-byteinspection/wholegameexclusion/actualcipherfit/newcorpus/key/meaning/solution. AuditSHA256'+hashlib.sha256(audit.read_bytes()).hexdigest()+'.',
'experiments/local_installation/RESULTS.md','Authenticated depot/original construction artifact or separately frozen executable-byte extraction trace; local metadata/archive parsing alone does not establish pristine build, puzzle source or authorship.']]
buf=io.StringIO(newline='');writer=csv.writer(buf,lineterminator='\r\n');writer.writerows(entries);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered completed N113calibration and N114archive scope; fixed target campaign remains live.')
