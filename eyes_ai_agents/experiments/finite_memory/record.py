import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());completion=json.loads((P/'check_completion.json').read_bytes())
assert check['status']==completion['status']=='PASS' and check['actual_decisions']==264 and check['control_decisions']==4224 and completion['full_raw_cells']==1036
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N365' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWfinite-ciphertext-memorydiagnostic/notarithmeticvariant; stationarycontextmraw/injectiveinput-to-outputtables/freefirstmIVwarmup/no inputcapforrejection. '
       'H1H2H3equalchoseninputsHYPOTHESES/outputfullvsentryfirstcellomitted; all8m0REJECT, outputH3+jointm1REJECTdirectE4raw67:69=26-79/W4raw70:72=26-63/samecurrentinputimpossible; allentrym1PASSpartial19codes/allm2..32PASS/m2partial4codes-notminimality. '
       'ThereforeNOgenerichiddenmemorynecessityfromtrimmedrepetitionsalone; NOTgroup-deckaction-realization/per-inputstatebijectivity/unconditionalPTfacts. '
       'Disclosedpostresultdeterministiccompletionunchangedentryjointm1mapping:850observed+727lowestunusedlegalentries/83x19fulltable/replayall1036/9IV1027body/96declaredidentities/universalnodoubles-uniqueinputdecode/CONSTRUCTEDCOMPATIBILITYONLY. '
       '19arbitrarycodesNOTlanguagealphabet/naive10053bitstable>6605rawbits/notoptimalMDL-historicalkey-simplemechanism-prediction. '
       '168tinycompletebinaryoracles/8fresh37inputknownmachinesm1-2-4-8/8288physicalcells; independentBFScomponents-allcertpaths-tablecolorings-seeds-sourcekeys/264actual+4224globalrenameinvariancedecisionsPASS/notnull-replications. '
       'SeparatecompletioncheckerALL1577entries-fullreplay-inputidentitiesPASS; hiddenbitreversible4inputcoalesce-divergeboundaryNOTEyeskey. '
       'Allfullsole1036retained/raw0basedheaderinclusivehalfopen/flatcertexplicitcorpusorder/allpreexposed/no unseen-eval-LM-keyrecovery-timeout-exclusionofgeneralFSM-GAK-XGAK-solution. '
       'ResultSHA256='+check['result_sha256']+' CountermodelSHA256='+completion['countermodel_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N365','Finite ciphertext-memory repetition boundary and visible-feedback countermodel','OBSERVED',scope,'experiments/finite_memory/RESULTS.md','Independently constrained mechanism with language/predictive recovery or valid extra group-readout premises; not arbitrary table completion or19codes as plaintext, hidden memory inferred without framing, or more windows-memory-color fits'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N365')
