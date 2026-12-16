import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and check['checked_restart_maps']==128 and all(check['gates'].values())
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N363' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWinverseinterface rawrPOSITION/readD[r]/swapD0-Dr/latentcardH83homophonic; NOTN173-176cardlabelinferredposition/orN293endpointinsertion-N311prefixflip. '
       'Usermagician-simplemachineprior motivationNOTrecipefact/arbitrarycommonCabsorbedH=GcomposeC/notinitialdeckrecovery/noextraordinal-update-clock-policysearch. '
       'EN37FI40/h0-h1/eightfreshC-G-carrierfullnineplants/prosepreviouslyexposed/fixed21k24kfinal20offsets/ALL90pctgatesPASS343-347-343-347-331-347-342-347of348/no conditioning-resample-retry. '
       'All16fits128starts32mnominalproposalscomplete/freezeTRAINthen348reserve; actual+controlALL72strings8252charsINCOHERENT/manualnotformalexclusion. '
       'Actualsuffixscoreshigheronecontrolall4modesNOTmeaning-pvalue/derivednuisancesnotmatched; pure0fixingrawrenamesareGAUGE/notnegatives/controlmoves0to82 preservingALLrawcopies-isomorphs-countmultiplicities-nodoubles. '
       'r0iffpreviouslatentcardrepeats=>sixconditionaldoublelettersNOTplaintext0meaning; all83latentlabelsseenTRAIN/no untrainedsuffixcells. '
       'Pre-fit21030tinygauge-inverse-zero fixtures; independentinversepositions8288physicalsourcecells/C-G-H/sourceoffsets/pinnedCounterALLdenseLMmodels/ALL128mapscalar-selection-freeze-fulloutputs-accuracy-control-inputkeycodehashPASS/notallproposals-globalopt. '
       'Fullsole1036unchanged/h0train688-h1externalraw0train679/body1027/reserve348/carriedstate/raw0basedheaderinclusivehalfopen/allpreexposed/no historicalkey-language-PT-mechanism-solution. '
       'ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N363','Position-input top-swap inverse codec with absorbed initial order','OBSERVED',scope,'experiments/position_top_swap/RESULTS.md','Independent new construction/representation evidence; not more ordinal/update/alphabet variants, score edge/fragments as meaning, actualzero as establishedplaintextdouble, or reciprocal decoder directions conflated'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N363')
