import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and check['actual_cases']==8 and check['invariant_control_cases']==128 and check['prior_witness']['nonpermutation_maps']==19
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N366' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWnecessaryvisible83statefixedP_inputPERMUTATION+uniqueinputdecode/raw0IV/all1027edges; NOTordinaryhiddendeckornewarbitrarykeyfit. '
       'H1H2H3samechosencodeHYPOTHESES/outputfullvsentryfirstomitted/8checks. NOnewINVERSEcontradiction; outputH3+jointsameN365FUNCTIONconflict26->79vs26->63/notindepnewCTevidence; allentryNO_PARTIAL_CONTRADICTION. '
       'IndividualclassesextendiblepartialpermsNOTjointboundedalphabet-key-meaning; joint754forcedclassesNOTalphabetlowerbound. '
       'AuditedN365specific19codecountermodelALL19mapsnonpermutation/200observedcode-outputinversecollisionclasses; artificialcode1 E1raw1prev50->66 andraw12prev70->66 witness/no alternatecoloringexclusion. '
       '97exhaustivetinypermutationoracles/eightfresh37inputL-Risotopepermutationfixtures/unconditioned/8288physicalcells/actionsbijective-inputdecodable/sourcekeys-seeds-IVs/independentBFS-allcerts-partialmaps/8actual128globalrenameinvariancesPASS/notnull-replications. '
       'Checkerfirstfixtureflat-orderFAILpreserved/check_initial.py; explicitcorpusnamesorderfixONLY/producer-result-seed-budgetunchanged/noproducerrun. '
       'Fullsole1036retained/9IV1027transitions/raw0basedheaderinclusivehalfopen/flatcertcorpusorder/allpreexposed/no LM-key-search-forecast-timeout-generalGAK-XGAK-FSMexclusion-solution. '
       'ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N366','Necessary visible-state permutation consistency of repetition hypotheses','OBSERVED',scope,'experiments/visible_permutation/RESULTS.md','Independent constrained construction/language-prediction evidence; not arbitrary joint completion or alphabet sweep,754classes as requiredinputs, specificcountermodelfailure as allcoloringsexcluded, or no partial conflict as actualkey'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N366')
