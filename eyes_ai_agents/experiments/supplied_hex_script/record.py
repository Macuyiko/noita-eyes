import csv,hashlib,io,json,re
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parents[1]
check=json.loads((P/'check.json').read_bytes());assert check['status']=='PASS' and check['supplied_script_unchanged'] and not check['supplied_script_executed'] and check['logical_native_fields_checked']==300
ledger=R/'ledger.csv';old=ledger.read_bytes();assert old.endswith(b'\n')
assert 'N373' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('User-suppliedDownloadsbuild_process_from_bin_hex_to_eye_strings.py AST/literalreview/UNCHANGED-UNEXECUTED/snapshotsha. '
       'ActiveE1+8COMMENTEDreferencearraysexactall150nativeuint64/300unmodifiedDWORDlogicalfields/currentinstalledMOVbytesindependentlybound. '
       'Everybase7wordEXACToneTRAILINGzero/150zerosZEROinteriorpayloadzeros; payload1..6 mapsglyph0..4+rowend5. Generalzero-deletionandunknownwordboundariesLOSSYcounterexamplesretained/butcanonical26wrap+greedyuint64inverseEXACTallfieldsincluding5634505C-ACF68674. '
       'Independentpower-summaximum-prefix reencoder141overflowboundaries/triangle-rowinverse/full1036PASS/notmerelyimageequivalence. '
       'Raw32exactmatches284distinctof300/7repeatDWORDgroups/2completepairgroups[(2E474A1F,29848A73)E1W1E2word2;(84925AE2,2929E6C7)E4W4E5word2]/no byte-reversal-XOR-hash-dictionary-BPEfit. '
       'Theseconstantsfullyaccountedbyvisibleformat/N12N115N283confirmedforNEWsuppliedartifact/notBPEmechanism-or-authorintentproof/notallmetadata-covertinterpretations-excluded. '
       'IndependentAST-commentparse/nativePEliteralfields/powers-base7/strideglyphs/maxwordlength/duplicates-counterexamples-sourceunchanged-codeplaninputhashesPASS/nativeSHA808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd/notpristinehistoricalauth. '
       'Fullsole1036retained/allpreexposed/raw0basedheaderinclusivehalfopen/nativeword-halfcoordseparate/no statisticalsearch-forecast-PT-key-language-cipher-solution. '
       'ResultSHA256='+check['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N373','Supplied raw-hex conversion script and exact native inverse','OBSERVED',scope,'experiments/supplied_hex_script/RESULTS.md','A specific unmatched literal/source discrepancy or independently predictive authoring construction; not genericzero-stripping loss as proof actualirreversibility, repeatedconstants as BPE proof, or more storage/hash variants after exact regeneration'])
new=old+buf.getvalue().encode();ledger.write_bytes(new);assert new.startswith(old)
manifest=R/'SHA256SUMS.txt';text=manifest.read_text();updated,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',hashlib.sha256(new).hexdigest()+r'\1',text);assert n==1
manifest.write_text(updated,encoding='utf-8',newline='\n');print('Recorded N373')
