import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS'
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N353' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('OrdinarysharedfixedPOSITIONpermute-emittop/arbitraryinitialdecks-inputalphabet-key-language. '
       'NEWindelawarealignmentrelaxation notN335fixedpositionretry: identicaloperationskeeprelativecardbijection/editresetsfreely. '
       'FullE1W1raw[0:n)or[1:n) entryframings BOTHminimum8/allshifts-insertions-deletions-substitutions/fullgridexact; fourinsertionsonlyimpossible. '
       'Allreversepotentialedgeslowercert+attaining8editpathupper; individualrunmapsNOTshared83key/truechosenoperationdistancecanbelarger. '
       'NoPTidentityorlocationsrecovered/generalindependentheadXGAKoutside; operationboundNOTunconditionalPTdistance. '
       'N242matchedsamebudgetcontrol9bothframings/onerealization-notpvalue/retainscounts-bigrams-repeat4gramsnotwholealignment. '
       '900tinybinarytracepairs stepwisemap-automatonoraclePASS;6fresh83card37operationfullninefixtures/fourknowninsertions/all12bounds4. '
       'Independentpreviousoccurrenceruns/directpathmaps/ALL3699270edgepotentialinequalities16grids/6216inversepositionphysicalcells/key-input-code-plan-corpushashesPASS. '
       'No solver-timeout-UNKNOWN-LM-keyfit-forecast; fullsole1036retained/onlyE1W1actualconstraints/allpreexposed/noholdout. '
       'Raw0basedheaderinclusivehalfopen/pathrelativeentryoffsetexplicit. ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N353','Insertion-deletion-aware ordinary-deck E1-W1 operation edit lower bound','OBSERVED',scope,'experiments/isomorphic_edits/RESULTS.md','Independent mechanism or plaintext evidence using this bound; not optimal relaxed paths as real edits, eight-vs-nine as significance, or automatic wider pair/shift/key/source sweeps'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N353')
