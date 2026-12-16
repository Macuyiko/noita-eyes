import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
audit=json.loads((P/'audit.json').read_text());assert audit['status']=='PASS_SOURCE_ESTIMATOR_FAILURE_AUDIT'
assert hashlib.sha256((P/'report.json').read_bytes()).hexdigest()==audit['report_sha256']
ledger=ROOT/'ledger.csv';old=ledger.read_bytes();rows=list(csv.DictReader(io.StringIO(old.decode('utf8'))));assert rows[-1]['id']=='N197' and all(r['id']!='N198' for r in rows)
digest=hashlib.sha256((P/'audit.json').read_bytes()).hexdigest();stream=io.StringIO(newline='')
csv.writer(stream).writerow(['N198','Temporal cross-moment global permutation assignment capability','OBSERVED',
    'NEWN188IV-cap30u-G-Ainference/adjacenttimefrequencyouterproducts/exactintegerHungarian/all83heads. IdealPSD-column-distance identity proves everyidealoptimumrecurrence/442tinycases independentlyallpermutationchecked; NOTfinite-recovery. Twofresh198001-2+relatedglobals198101-2 ALLFAIL support78-80vs30; twosplit-token-shufflecontrols80-81. ALL498assignments finish/about3.14fitsecs/0timeouts; allactualfitsUNRUN. Independent2054physicalsourcecells/498matrix-dualcertificates/support-selection-suffix/RNG-controls-global-scores/1damageddualPASS. Highsuffix334-347of348with78-81supportNOTcharacteraccuracy; labeltiescanchangechosenkey-notoptimalmatrixscore. Initialpre-fitIVinverseStopIterationpreserved/onlytop=hfixbeforefits. SourceIIDuniformassumptionNOTNoitafact; noarbitraryreserve-exclusion-key-language-meaning-solution. Full1036solecorpusunchanged/679bodyprefix9IV348suffixoutsidefit/preexposed. AuditSHA256'+digest+'.',
    'experiments/iv_temporal_assignment/RESULTS.md',
    'Substantively additional temporal coordination or independent construction information; not ideal-data theorem as finite recovery, extra restarts of certified-optimal empirical assignment, high wide-support suffix admission or failure as family exclusion.'])
ledger.write_bytes(old+stream.getvalue().encode('utf8'));manifest=ROOT/'SHA256SUMS.txt';lines=manifest.read_text().splitlines();assert sum(l.split('  ',1)[1]=='ledger.csv' for l in lines)==1
manifest.write_text('\n'.join(hashlib.sha256(ledger.read_bytes()).hexdigest()+'  ledger.csv' if l.split('  ',1)[1]=='ledger.csv' else l for l in lines)+'\n');print('Registered N198; only ledger manifest pin updated.')
