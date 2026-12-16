import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS'
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N357' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWindependentheadFIXED(P,h)percharacter-or-code/readD[h]thenDcomposeP/output-onlyisomorphruns/notN353enteringtopconstraint. '
       'SameE1W1pair/raw[0:n)or[1:n)firstcellisREADOUT/arbitraryearlierstates/allindel-substitutionplacements BOTHminimum6relaxation/fourinsertionsaloneimpossible. '
       'LowerpotentialALLedges+attaining6path/twosub-fourinsertwitnessNOTrealeditlocations/shared83keymayneedmore. '
       'N353eightunchanged/differententry-transitionframing explicit; PTboundONLYdeterministicfixedpairpercharacter/random-state-dependentaliasesoutside chosen-codebound. '
       'N242samebudgetcontrol8bothframings/onectrl-retainscounts-bigrams-repeat4grammultiplicitiesNOTwholealignment/no pvalue-replication-XGAKidentification. '
       '961tinybinarytracepairs-length0..4 stepwiseoraclePASS/6fresh83card37head-fullninefixtures/twosharedupdates/randomcategories/fourinsertions/ALL12min4/noadj-coverage-languageconditioning. '
       'IndependentpreviousoccurrenceALLruns/3864764potentialedges16grids/directpathmaps/6216inversepositionknownphysicaloutputs/key-input-code-plan-sourcehashPASS. '
       'Nooptimizer-timeout-UNKNOWN-keyfit-LM-forecast/sourceorheadretuning; fullsole1036retained/onlyE1W1actualconstraints/allpreexposed/raw0basedheaderinclusivehalfopen/pathconsumedoutputsrelativeexplicitstart. '
       'NoPT-key-language-mechanism-solution. ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N357','Independent-head output-only E1-W1 edit lower bound','OBSERVED',scope,'experiments/independent_head_edits/RESULTS.md','Independent mechanism or plaintext evidence using this bound; not a relaxed minimum path as a real key/alignment, extending ordinary entering-top bounds to all XGAK, or automatic extra pair/head/source sweeps'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N357')
