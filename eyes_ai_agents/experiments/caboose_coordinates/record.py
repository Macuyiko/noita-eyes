import csv,hashlib,io,json,re
from pathlib import Path
H=Path(__file__).resolve().parent;ROOT=H.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
c=json.loads((H/'check.json').read_bytes());assert c['status']=='PASS' and c['occurrences']==6 and c['caboose']=='STILL_UNLOCATED'
assert sha((H/'result.json').read_bytes())==c['result_sha256'] and sha((H/'check.py').read_bytes())==c['checker_sha256']
old=(ROOT/'ledger.csv').read_bytes();assert old.endswith(b'\n')
assert 'N378' not in {r['id'] for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig')))}
scope=('SpecificN360Caboosedefinitionlinkgap/EXACT2primarypagesCaboose->IsomorphsGapPatterns/nootherpages-images-queries-revisions-contact-creatorhunt-exec. '
       'FiveexactASCII32literals/6occurrencesONLY E1[40:49),[68:77);W1[40:49),[70:79);E2[45:54),[80:89)/A.B.CB.AC. Sourcefirst41-41-46ONEBASEDsubtract1/distances28-30-35unchanged. '
       'Caboose2cellendpointsSTILL_UNLOCATED/noinsertion-PTidentityfromstartdistances/noallwindow-extensions-editfits/IIDsignificanceNOTadopted. '
       'Initialproducerwrong0basedassertFAILbeforeartifact/checkermissingresultFAIL/originalscriptspreserved/correctedONLYplanned0or1basedconventiontest. '
       'Independentnumericliteral-allpairroles-completematchcoverage-sourceanchors-hashesPASS/renderedtooltextnotHTTP-revisionauth. '
       'Fullsole1036unchanged/preexposed/raw0basedheaderinclusivehalfopen/noLM-fit-forecast-key-PT-language-mechanism-solution. '
       'ResultSHA256='+c['result_sha256'])
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerow(['N378','Original Caboose reference link and exact six isomorph-anchor coordinates','OBSERVED',scope,'experiments/caboose_coordinates/RESULTS.md','Exact independently supplied Caboose endpoints or concrete mechanism evidence; not more page/window sweeps, source IID ranks as controlled significance, or start-distance differences as plaintext insertions'])
new=old+buf.getvalue().encode();(ROOT/'ledger.csv').write_bytes(new);assert new.startswith(old)
p=ROOT/'SHA256SUMS.txt';text,n=re.subn(r'[0-9a-f]{64}(  ledger\.csv)',sha(new)+r'\1',p.read_text());assert n==1
p.write_text(text,encoding='utf-8',newline='\n');print('Recorded N378')
