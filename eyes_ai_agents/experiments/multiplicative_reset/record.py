import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and check['checked_restart_maps']==64 and all(check['gates'].values())
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N355' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('Onefixednumericmultiplicativefeedback r=current/previousmod83 in2..82/body0paragraphseparator-reset1/raw0externalIV/sharedhomophonicF; NOTN17logdifference/no stateorder-key-reset-marker-sweep. '
       'EN37/FI40lettersdigits-space/bothfresh2fixturegatesPASS345-345/343-346/339-347/346-347 reservednonseparators; freshmaps-carriers/exposedprose/sixspace-to-paragraphchoicesexplicit. '
       'Actual+global0-1fixingrawrenamecontrol eachlanguage ALL36fullpanelstringsINCOHERENT/4108displaypositions/manualnotformalexclusion. '
       '8fits64starts16mnominalproposals/allcomplete/no600safety/refit/retry; freezeTRAINmapthenreserve. '
       '675fitted346reservedcharacter-cells+9IV+6explicitmarkers=full1036;2reservemarkersNOT348characterpredictions/statecarriedacrosssplit/4gramsbreakatparagraph. '
       'Actual-controlsuffixscore EN-4.890215vs-4.953682 FI-4.368325vs-4.304920/notmeaning-pvalue/onectrlpreservesALLrawcopies-isomorphs-markerpositions-countmultiplicities-nodoubles. '
       'Independentforwardenumcodec/CounterALLdenseLMprobabilities-exacthashes/ALL64mapscalar-selection-freeze-outputs/source4144rawcells/keys-control-coordinatesPASS/notallproposals-globalopt. '
       'InitialcheckerJSONsortedpanelorderfailed/preserved/checkerONLYcanonicalnamesloopfix/no producer-model-resultchanges-reruns/AUDIT_NOTE. '
       'Solefull1036unchanged/raw0basedheaderinclusivehalfopen/preexposedretrospective/noPT-key-language-mechanism-solution or generalfamilyexclusion. '
       'ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N355','Fixed numeric multiplicative feedback with explicit zero paragraph reset','OBSERVED',scope,'experiments/multiplicative_reset/RESULTS.md','Independent construction or genuinely different identifying evidence; not extra reset/marker/order/alphabet variants, fitted fragments or a one-control score edge as plaintext, or incoherence as general family exclusion'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N355')
