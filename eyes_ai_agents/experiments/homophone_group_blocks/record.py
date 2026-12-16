import csv,hashlib,io,json,re
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
c=json.loads((H/'check.json').read_bytes());assert c['status']=='PASS' and not c['gate'] and c['maps_checked']==624
assert sha((H/'result.json').read_bytes())==c['result_sha256'] and sha((H/'check.py').read_bytes())==c['checker_sha256']
old=(ROOT/'ledger.csv').read_bytes();assert old.endswith(b'\n')
assert 'N377' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWcoordinatedalpha-betaBINARYGROUPsplits/notglobalrename-wordinsert-singlecoordinate. SameN375F166orientationhomophony/English27/raw0external/trained5grambyte-mean*entropyheuristic. '
       'Each8startsN37532sweepwarmup+4sweepsall351charpairs/exhaust2^m,m<=12typesmass-ranked-index-tie/fixedGrayfirstbesttol1e-10/noextras. '
       'Freshnaturalprosefinal20offset45000-48000seeds377001-2/noresampling. BothgatesFAIL22-10of348vs314/actual-controlUNRUN/UNKNOWNfamilyNOTexcluded. '
       '2294784warmup+46735788reportedgroupcandidates/selectedtrain565.544-567.703vsTRUE681.826-689.315postselection/no_refit=>searchshortfall. '
       'Independent160completegroupassignment-maskchecks/32objectives216conditionals/624retainedmaps/1036physicalorientations2072sourcecarrierrawcells805controlatoms-sourceRNG-freezes-selection-output-hashesPASS/notallrealcandidatepaths-or-globaloptimum. '
       'FrozenN370phasecontrolsamebudgetconditionalgate/notPvalue/noLM-resource-alphabet-PTclaim. '
       'Fullsole1036unchanged/preexposed/raw0basedheaderinclusivehalfopen/train679reserve348/type2v+rawparity/noPT-key-language-mechanism-solution. '
       'ResultSHA256='+c['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N377','Exact binary homophone-group block inference for trained orientation maps','UNRESOLVED',scope,'experiments/homophone_group_blocks/RESULTS.md','Independent structural/language identification or fundamentally different recovery; not larger binary blocks or altered temperatures-starts-sweeps after these failed fresh gates, and not actual scoring despite failed gate'])
new=old+buf.getvalue().encode();(ROOT/'ledger.csv').write_bytes(new);assert new.startswith(old)
p=ROOT/'SHA256SUMS.txt';text,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',sha(new)+r'\1',p.read_text());assert n==1
p.write_text(text,encoding='utf-8',newline='\n');print('Recorded N377')
