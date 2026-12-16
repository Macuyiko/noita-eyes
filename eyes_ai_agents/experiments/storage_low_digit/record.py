import csv,hashlib,io,json,re
from pathlib import Path
H=Path(__file__).resolve().parent;R=H.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
c=json.loads((H/'check.json').read_bytes());assert c['status']=='PASS' and c['low_digit_variants']==1050
assert sha((H/'result.json').read_bytes())==c['result_sha256'] and sha((H/'check.py').read_bytes())==c['checker_sha256']
old=(R/'ledger.csv').read_bytes();assert old.endswith(b'\n');assert 'N379' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('NEWusercommunityfinalzeroquestion/N115looppredividesby7thenemitquotientmod7minus1/whileword>7/reverse. ONE512bytehelperVA0xdfdc80acquired/sameinstalledPEhash/two32DIVunsigned64denominator7quotientpath-bound. '
       'Finalbase7digitUNCONDITIONALLYDROPPED/notzero-terminatorsearch-or-checksumvalidationINTHISLOOP. All150canonicalwords0suffix/ALL1050lowdigit0..6variantsuint64-safe-sameoutput. '
       'E5last0x8C140=(260)7=>up+rowend/[140..146]same/unpadded20=(26)7losesrowendunderSAMEloop. Differentdecoderneedsnopadding; authorintentunknown. Center-eye0stored1/leadingzeroargumentdifferentissue. '
       'NativeinverseMANYTOONEwithoutcanonicalzeroformat; N373exactACTUALcanonicalinverseUNCHANGED/suppliedzero-filterNOTarbitrarymodifiednativeequivalence/noBPE-hiddenkeyproof. '
       'IndependentcurrentPEbytes-calltargets-powers-allwords-variants-division50smallcases-source-code-inputhashPASS/noexe-gameexec/fullformalhelperformatproof. n7skipped/n49invalidpayloadedgeexplicit. '
       'Fullsole1036unchanged/preexposed/raw0basedheaderinclusivehalfopen/nativewordsVAsseparate/noLM-fit-PT-key-language-intent-solution. '
       'ResultSHA256='+c['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N379','Native trailing base7 digit is discarded padding rather than a validated terminator','OBSERVED',scope,'experiments/storage_low_digit/RESULTS.md','Independent authoring-side check or new unaccounted field; not fixedzero as historical-intent proof, native multiple-preimages as failure of canonical inverse, or more arbitrary storage/hash/cipher variants'])
new=old+buf.getvalue().encode();(R/'ledger.csv').write_bytes(new);assert new.startswith(old)
p=R/'SHA256SUMS.txt';text,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',sha(new)+r'\1',p.read_text());assert n==1
p.write_text(text,encoding='utf-8',newline='\n');print('Recorded N379')
