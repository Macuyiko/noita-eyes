import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and not check['calibration_gate'] and check['actual_jobs_run']==0
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N362' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('EXACTgauge N361ordinary83action/distinctheads/arbitraryindependentframes unchanged: hfix0/Pprime=hPhinv/Qprime=Qhinv/chooseh=swap0u composedQref =>ONEQreffixedswap. '
       'Eliminates82!physicalcoordinateorbit/freelyactingcompleteframe/NOTkeyinformation-otherframesequal-literalshufflegrammarinvariance. '
       'Referencefrozenmaxdistinctbodylabels/canonicaltie/noalternatives; pinnedN361builderBYTEsame+83frameequalities/samenative30s-parent120s-1536MiB. '
       'Beforefullfits249704tinyphysicalkeys/twoops-twoIVs/allobservedtracespreserved/orbits1-2-6/fullmultiplicity+digestindependentPASS/26exposedtinydecisionscompleteoraclesPASS. '
       'Fresh362001-2fullnine83card9opkeys/original-normalized2054bodyoutputsagree/nottruthsuppliedfitter/no conditioning. '
       'BOTHUNKNOWNtimeout30.091-30.078snative/allnormalexit0reaped/parent31.482-31.487s/no guards; calibrateddecisionFAIL=>BOTHfrozenactualprintable-controllettersUNRUN_GATE/notretries. '
       'Independentinversegauge-explicitrelabel-physicalreplay/input-originalnormalizedkey-code-plan-helper-formulaassertions-triecounts-guard-processhashPASS/notnativebranchproof-or-practicalrecovery. '
       'No source-head-reference-budgetchanges/forecast-modelrank/PT-key-language-mechanism-exclusion-solution; fullsole1036retained/1027body+9external/raw0basedheaderinclusivehalfopen/p0absorbed/alltargetpreexposed. '
       'InputsSHA256='+check['inputs_sha256']+' ProcessesSHA256='+check['processes_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N362','Exact reference-frame coordinate gauge and normalized finite-action capability','UNRESOLVED',scope,'experiments/frame_gauge_action/RESULTS.md','Independent identifying information or genuinely different demonstrated full-size inference; not82!symmetry as performance/recovery proof, additional references or unchanged solver budgets, UNRUN as excluded, or normalization as known physical key'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N362')
