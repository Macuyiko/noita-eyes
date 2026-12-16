import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and check['fits']==2 and not check['gate'] and check['checked_retained_maps']==544
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N367' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWcoordinatedGLOBALcharactertranspositionsall166endpoints/83pairuniqueness+identitypartitionpreserved/addressesN346N347localbarriers/notmorestartstimeonly. '
       'UNCHANGED83distinctEN37nonoverlappairs/raw0external/quadKLheuristic-notnormalizedpoollikelihood. '
       'Twofresh367001-2LMgeneratedunconditionedpool-carriers/gateFAIL231-231of696chars66-61of348blocks/NOactual-controlfits/UNRUN_GATE/notcipherexclusion. '
       '8starts16sweeps83fullpairconditionals+666globals/fits2starts16/27346176legalpairs170496globalproposals21041acceptancesinclzerodelta/allcomplete/no600softguard. '
       'PostselectionNOREFITtruekeys-2089.353/-2000.301betterthanselected-3251.788/-3020.415=>failedoptimization/no globaloptimality-uniqueness. '
       'DisclosedpostselectiontruthconfusionrowmaxboundsANYglobalrenameincludingnonbijective<=389-375of696<627gate; selectedendpointgroupingwrong/notallkeys-Eyes. '
       'Independent1332globaldeltafullscores/pinnedCounterALLdenseLMhashes/sourcepool-carrier-IVseeds2072rawfixturecells/ALL544retainedmaps-scalar-selection-freeze-fulloutputs-metrics-budgets-admissionPASS/notallstochasticdraws. '
       'N347conditionalhashreuse/notfreshfullconditionalaudit/N242controlpreparedhighercontextdifferentNOTfit-null-pvalue. '
       'BeforepreflightbaregibbsimportFAILpreservedrun_initial.py/localtinyblocklayoutcopyONLY/no model-seed-budget-resultchange; producer2738terminal0. '
       'Fullsole1036retained/1027bodyblocks2054chars/train679blocks1358chars/reserve348blocks696chars/raw0basedheaderinclusivehalfopen/expanded2*(rawpos-1)/alltarget-sourceexposed/nohistoricalkey-language-PT-mechanism-solution. '
       'ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N367','Global character-block moves for unchanged learned-digraph recovery','UNRESOLVED',scope,'experiments/digraph_global/RESULTS.md','Independently justified coordinated endpoint-partition recovery or construction evidence; not more global swaps/sweeps/temperature/seeds, failed diagnostic as cipher exclusion, oracle relabel bound as target evidence, or fragments as plaintext'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N367')
