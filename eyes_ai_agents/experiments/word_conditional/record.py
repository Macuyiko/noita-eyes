import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and not check['gate'] and check['fits']==2 and check['retained_maps_checked']==288
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N371' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWcompleteDICTIONARYwordcandidateblocks/fullsharedkeyscore/noopdedup/onewaytypesamples+bestretainALLevaluatedvalidkeys/notadditionalN370starts-budgetonly. '
       'UNCHANGEDtwoorientationF83homophonic/type2raw+rawparity/EN37/raw0external/N369quadKL+wordspellingmixture/source-weights/no PTidentities. '
       'Twofresh371001-2naturalprosesame33k36kfinal20passages/exposed-sameauthor/perphase83min2aliases/unconditioned/nodoublecarriers. '
       'GatesFAIL51-59of348/traincoverage159-157of166/actual-controlUNRUN_GATE. Truekeys-2106.051/-2040.141betterselected-3345.908/-3349.385postfreezeNOREFIT=>searchfailure/no uniqueness-optimality-cipher-languageexclusion. '
       '2fits16starts16sweeps/3200000localcalls2304wordblocks1261637slots1118685scored142921invalid31noopdups/4318685objectives/311changedwords/allcomplete/no timeout-retry-retune/notfullposteriorconditional. '
       '78finite67invalid1duplicate-noopfullcompiledvectors/independentCounterlexical/sourceseeds-key-alias-carriers2072rawcells/ALL288retainedmaps-scalar-selection-freezes-outputs-accuracy-budgets-gatePASS/notallrandomblocks-unloggedcandidates-globalopt. '
       'EXACTpriorN370control363changes-reusednotredrawn/source-audit-hashes+phasehists-bigramsrechecked/no freshnull-pvalue-targetscore. '
       'Fullsole1036retained/9external1027outputs/train679reserve348/raw0basedheaderinclusivehalfopen/typecoordinateexplicit/allpreexposed/no historicalkey-language-PT-mechanism-solution. '
       'ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N371','Complete dictionary-word blocks for unchanged two-orientation recovery','UNRESOLVED',scope,'experiments/word_conditional/RESULTS.md','Independent identifying information or substantively different globally coordinated recovery; not vocabulary-phrase-temperature-budget expansion, failed gate as cipher exclusion, source scores as actual evidence, or partial synthetic accuracy as target admission'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N371')
