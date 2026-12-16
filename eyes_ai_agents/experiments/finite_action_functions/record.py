import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and check['calibration_sat']==check['frozen_source_sat']==0
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N361' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('ReopensN321preparationlimit viaNEWdirectfinite83forward-inverse7bitUF/no500kpair-cliquebudget. '
       'OrdinaryfixedPchar/arbitraryindependentIV/Q=D0Pp0/reversedprefixendpoint/raw0external; ADDSdistinctheadsreversibilitynotN321samenullscope. '
       'Twofresh361001-2fullnine83card9operationknown-answer+UNCHANGEDN320actualprintable-controllettersfrozenquotes/differentprofilesNOTstatpair. '
       'ALL4UNKNOWNtimeout/native30.073-30.131s/zero models; allbuild0.566-0.750s/formulas923736-1307476bytes/7004-13976assertions/trie56063-56309NOTdegreebound. '
       'Sequentialonequery30snative120sparent1536MiBsampleguard/allnormalexit0reaped/no guardtrigger/peak366743552-408330240bytes/no retries-extensions-sourceorheadretune. '
       'FreshdecisioncalFAIL/frozensourcejobsEXPLORATORYpredeclaredSAT-only-certification/NOsource-exclusion-key-PT-mechanism-language-solution/fullsizeUNSATnone. '
       '26tinycompletehead-distinct-key-frameoracles4SAT22UNSAT/passalltinyphysicalkeys/knownsource2054inversepositioncells+absorbedendpointchecks/runtimeguardsPASS. '
       'Independentunchangedquotes/job-formula-hashes-assertioncounts/distinctsubstringtriecounts/code-key-input-runtime-processchecksPASS/notnativebranchproof-globalopt-or-fullsizerecovery. '
       'Fullsole1036retained/9explicitexternal+1027ALLbodyconstraints/p0absorbednotdeleted/raw0basedheaderinclusivehalfopen/bodyt=rawt+1/allpreexposed/noholdout-forecast. '
       'InputsSHA256='+check['inputs_sha256']+' ProcessesSHA256='+check['processes_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N361','Direct finite83 permutation-function source-assignment decision capability','UNRESOLVED',scope,'experiments/finite_action_functions/RESULTS.md','Independent identifying information or substantively demonstrated full-size recovery; not more unchanged UF runtime/encoding churn, successful build as a finite key, larger symbolic graph as degree, or UNKNOWN as source/family exclusion'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N361')
