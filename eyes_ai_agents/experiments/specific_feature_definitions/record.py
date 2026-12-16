import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS'
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N360' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('Exactly2originalLymmfeaturepages/Caboose-Obstacle/nootherpages-images-queries-exec-auth-contact/headrefresh. '
       'Obstacle frozenalignedequalityprofile4diff-4same-4diff-13same reproducesONCE E1W1raw[25:50)aftershared[1:25);99alignedcomparisons/W1tail4explicitlyunpaired/fullsole1036unchanged. '
       'Both4differentblocks[25:29)-[33:37)allunique0123/localisomorphic/entry5also01234 =>localpassONLY/notPTidentityorfinitekey. '
       'OldN335raw7-25contextforcesoneordinary-inputdifferenceSOMEWHERE[8:26); localizinginsidefirst4requiresprecedinginputidentitypremise/word-swapNOTfact. '
       'N306[33:50)-N335-N353-N357relatedalreadyknown/notnewindependentCTsignal. '
       'Caboosesource2celladditiondescriptionhasnoexactsnippet-coordinates/NOclaimedreproduction-infixmeaning/NOallwindowsearch/sourcecrib. '
       'Beforetargetseparatefrozenreproplan/profile-pairs-only/nooffset-length-metricvariants; independentchangeboundaries-allmatches-pairwiseequalities-oldcertificate-source-input-code-planhashPASS. '
       'RenderedwebstringsnotHTTP-commitauth/displayed2025dates/notnewcreatoralgorithm; allpreexposed/raw0basedheaderinclusivehalfopen/nooptimizer-key-LM-fit-statisticalnull-prediction-PT-language-mechanism-solution. '
       'ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N360','Original Caboose and Obstacle definitions with canonical obstacle reproduction','OBSERVED',scope,'experiments/specific_feature_definitions/RESULTS.md','Exact additional feature coordinates/recipe or independent meaning evidence; not source names and illustrative words as cribs, unlocated caboose as an established insertion, or automatic extra page/window/source sweeps'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N360')
