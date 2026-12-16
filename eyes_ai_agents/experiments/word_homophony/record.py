import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and check['gate'] and check['fits']==4 and check['retained_maps_checked']==864
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N369' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('ReopenN06viaNEWwordlexicalscore+homophone-awarewholewordspanmoves/sourceN368adaptationNOTpublishedsolverreplication. '
       'OrdinarystaticF83->EN37lowerdigits-space/raw0external/NOTdigraphrecovery/no decoder-alphabet-languagevariant. '
       'ScorequadKL+wordmixture0.9empirical0.1geometricIIDspelling/OOVlengthcost/first70samecachedsource/truncatedwordincluded/notnormalizedfixedlengthcipherlikelihood. '
       '64pctreassign16pctswap20pctwordspace-word-space/globaltypeupdates/onewayequalityallowsmerges/asymmetricproposalsNOTposteriorMCMC. '
       'Twofreshnaturalprosefinal20offset27k30k369001-2/min2aliases/nodoublecarrier/no coverageconditioning-resample/sameauthor-exposed; gatesPASS346-348of348/prefixcoverage80-83/true-training-scoreequalsselected-postfreezeNOTuniqueness. '
       'Admittedactual-controlALL18completepanelstrings2054charsINCOHERENT/no fragmentcrib; reserves-8.054401vs-7.911105controlBETTER/notpvalue/familyexclusion. '
       '4fits32starts8mnominalcomplete/5119240reassign1280286swap1600474word165570invalid7834430scored/535848local13349wordacceptinclnoops/no timeout-retry-retune. '
       'IndependentCounterALLdenseLMhashes/sortedprefixwordtrie-fallback/32nativeobjective16Pythonwordassignmentfixtures/2072fullsourcekey-carriercells/ALL864retainedmaps-scalar-selection-freeze-fulloutputs-metrics-gate-countersPASS/notallstochasticdraws-nativepaths-globalopt. '
       'N242counts-bigrams-endpoints-repeat4grammultiplicitiesnotallcontexts/raw3gramsDIFFER/samebudget/all83targettrainseen/no unseenreservefill. '
       'Fullsole1036retained/9external1027body/train679reserve348/raw0basedheaderinclusivehalfopen/allpreexposed/nohistoricalkey-PT-language-mechanism-solution. '
       'ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N369','Word-scored homophone-aware whole-word direct recovery','OBSERVED',scope,'experiments/word_homophony/RESULTS.md','Independent construction plus fresh recovery calibration; not lexical weights-lengths-language-header retuning, ordinary83character success as digraph validation, isolated words as cribs, or heuristic no-lead as general exclusion'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N369')
