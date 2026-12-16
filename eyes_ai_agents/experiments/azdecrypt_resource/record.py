"""Register completed source review and resource audit; preserve old ledger bytes."""
import csv, hashlib, io, json, re
from pathlib import Path
H=Path(__file__).resolve().parent; R=H.parent.parent
def digest(b): return hashlib.sha256(b).hexdigest()

check=json.loads((H/'check_result.json').read_text())
assert check['status']=='PASS' and check['trees_reconstructed']==442
assert digest((H/'result.json').read_bytes())==check['result_sha256']
assert digest((H/'check.py').read_bytes())==check['checker_sha256']
paper=H.parent/'general_bigram_paper'
(paper/'RUN_STATE.md').write_text('# Terminal source review\n\nCached primary PDF source review complete; direct PDF fetch failed, no original PDF bytes.\nNo live process or foreign solver execution. Findings in RESULTS.md; resource audit N374.\nNo local cipher recovery or replication. Puzzle remains unsolved.\n')
hashes={p.name:digest(p.read_bytes()) for p in paper.iterdir() if p.is_file() and p.name!='source_hashes.json'}
hashes['../../data/corpus.json']=digest((R/'data/corpus.json').read_bytes())
(paper/'source_hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
entries=[
 ['N372','Published general-bigram challenge method and resource requirements','REPORTED_UNAUDITED',
  'Primary2025DuninVanEyckeSchmehHelmHistoCryptpaper cachedPDFtextreview/directPDFtimeout-NOrawPDFauth. Two-new-types-per-cipherbigram/typeletterhillclimb/softduplicatepairpenalty/large8gram14GBresource/humancribcleanup/phantomsolves. EndpointreductionmatchesN368;resource-penaltydifferenceidentified/notcompletealgorithmreplication/notlocalrecovery. Developerforumfirstpageonly/publicDrivevisiblelabel-hrefdiffer/notassumedsamepackage/noexeexecuted. Fullsole1036unchanged/preexposed/raw0basedheaderinclusivehalfopen/noPT-language-key-fit. Exactsnapshotandcorpushashesretained.',
  'experiments/general_bigram_paper/RESULTS.md',
  'A concrete separately frozen resource/inference recovery gate, not published performance as local calibration or repeated tiny language-count substitutions'],
 ['N374','Pinned pretrained AZdecrypt fivegram resource and loader audit','OBSERVED',
  'Publicdoranchakmirrorcommit3f3e1f18195bb471eae548c69a2a7cc1fe4d2223;4filesREADME-source-INI-gzipGitblobsverified/all442Gittreesreconstructedroot626ce760774ca566e31c21d208ce4aad501156fe. APIshaechoNOTroot. Gzip6580433dense14348907bytes27^5unsignedbyteEnglishletters+space/exactalphabet/frozenlastindexfastestFreeBASICprimarydocs+loader. SHA25604e19874b16b10829113f84b7cf512653af7a8b2b3e0a5738661d93fa7f213a8. Independentstreamhistogram243toy258addresschecksPASS/rawlookup-sumonly/NOTfullAZdecryptobjective-or-normalizedLM/noforeigncodeexecuted/notauthhistoricalbuild. Fullsole1036unchanged/preexposed/raw0basedheaderinclusivehalfopen/NOtargetscoring-fits-forecast-language-mechanism-key-plaintext. ResultSHA256='+check['result_sha256'],
  'experiments/azdecrypt_resource/RESULTS.md',
  'A separately frozen planted recovery gate with actual trained resource; no alphabet/language forcing or paper8gram replication claim from5gram parser success']]
ledger=R/'ledger.csv'; old=ledger.read_bytes(); assert old.endswith(b'\n')
ids={r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
assert not ids.intersection({'N372','N374'})
buf=io.StringIO(newline=''); csv.writer(buf,lineterminator='\n').writerows(entries)
new=old+buf.getvalue().encode(); ledger.write_bytes(new); assert new.startswith(old)
p=R/'SHA256SUMS.txt'; t=p.read_text(); t,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',digest(new)+r'\1',t); assert n==1
p.write_text(t,encoding='utf-8',newline='\n')
print('Recorded N372 and N374; previous ledger bytes preserved')
