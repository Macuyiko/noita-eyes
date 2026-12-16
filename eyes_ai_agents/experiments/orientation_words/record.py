import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and not check['gate'] and check['fits']==2 and check['retained_maps_checked']==432 and check['control_changed_cells']==363
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N370' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWphysicaltriangleorientationselectedtwohomophonicF83maps/type2raw+rawparity/166entries/sharedpanels/raw0external/no unknownphase-globalflipGAUGE. '
       'Physical1036evenupright-oddinvertedverified/cipherroleHYPOTHESIS; NOTN263injectiveperiodic+equalPTpremises/no PTidentitieshere. '
       'UNCHANGEDN369EN37quadKL+lexicalsource-weights-wordmoves-8x250k/T15to0.5/kernelonly7typecount83to166changes. '
       'Freshnaturalprosefinal20offset33k36k/370001-2/phasealiasmaps-min2legalnodoublecarriers/no conditioning-resample/sourceexposed-sameauthor. '
       'RecoveryFAIL11-28of348/traincoverage157-159of166; truekeys-2106.051/-2040.141betterselected-3319.114/-3316.275afterfreeze=>missedknownbetterstates/notobjectiveopt-uniqueness-familyexclusion. '
       'Actual-controlUNRUN_GATE/no targetPT-score; controlfrozenPREfit370201firstdraw363changes/phase-labelledprotectedEulerpertrain-suffix/perpanel-splitphasecounts-bigrams-rawcounts-bigrams-end4-nodoubles-exactglobalrepeat4grammultiplicities-copypaths preserved/notuniformnull-pvalue. '
       'Independentglyphrowsall1036orientations/32nativeobjectives16Pythonwordassign16Eulerfixtures/1685atoms-orders-invariants/2072physicalsource-key-carriercells/ALL432retainedmaps-scalar-selection-freezes-outputs-recovery-countersPASS/pinnedCounterlexicalhelper/notallnativepaths-globalopt. '
       '2fits16starts4mnominal3939610scored60390invalidword/allterminal0/no timeout-retry-retune. '
       'Fullsole1036retained/9external1027outputs/train679reserve348/raw0basedheaderinclusivehalfopen/typecoordinateexplicit/allpreexposed/no historicalkey-language-PT-mechanism-solution. '
       'ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N370','Word-based recovery of two triangle-orientation homophonic maps','UNRESOLVED',scope,'experiments/orientation_words/RESULTS.md','Independent identifying information or substantively different recovery with fresh gate; not period-phase-map-lexical-budget retuning, geometry as establishedcipherrole, or failed calibration as orientation-model exclusion'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N370')
