import csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes()
assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N120'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((HERE/'audit.json').read_text());r=json.loads((HERE/'report.json').read_text());receipt=json.loads((HERE/'checker_resolution.json').read_text());assert a['status']=='PASS_BOUNDED_STATIC_UNKNOWN' and r['status']=='UNKNOWN_NO_UNIQUE_PEER' and not r['trace_performed'];assert a['source_matches']==1 and a['development_matches']==0
assert sha(HERE/'check.py')==receipt['original_checker_sha256'] and sha(HERE/'check_resolved.py')==receipt['resolved_checker_sha256']==a['code_sha256']
derived=(HERE/'check.py').read_text()
for change in receipt['replacements']:assert derived.count(change['old'])==1;derived=derived.replace(change['old'],change['new'])
assert derived==(HERE/'check_resolved.py').read_text() and sha(HERE/'report.json')==a['report_sha256']
for record in r['records']:
    strings={s['text'] for s in record['keyword_strings']['selected']};assert {'ThreeEyesAreWatchingYou','SecretsOfTheAllSeeing'}<=strings
entry=['N121','Bounded installed release/development renderer fingerprint comparison','OBSERVED',
'Fixed99byte/91concrete2absoluteaddrmask releasecalleeVA61ec60matchesoncefile2220128;ZEROdevmatch=>UNKNOWNnotabsent/compiledout/generatorclaim. Tracegateclosed/only256sourcebytescached/nopeer-callgraph/Noitafit. Exact20ASCIIkeywordstrings10eachincludeThreeEyesAreWatchingYou+SecretsOfTheAllSeeingBOTHimages/rolesUNESTABLISHED/newsourceleadsNOTkey/plaintext/APIassertion. N115inputhashesunchanged/localunsignednotpristinedepotauth/no gameDLLcreatorcodeexec. Syntheticrelocation2/opcode1/relative2checks;independentmaskedanchor/full.text/manualstrings/PE/knowncall+3damagesPASS. OriginalcheckerEXIT1StopIterationnonexistentrelativefieldPRESERVED;exact3fixture/selfhashreplacementresolvedcheckerreceipt/noinputmodelresultchange. All1036corpusunchanged/no ciphermechanism/creatorauth/solution. AuditSHA256'+sha(HERE/'audit.json')+'.',
'experiments/dev_renderer_trace/RESULTS.md','Separately bounded direct reference/registration evidence for the two literal phrases or independently justified source mapping; not a broader retry of failed fingerprint or literal strings as cipher keys/developer confirmation.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins;ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('N121 bounded UNKNOWN/source literals recorded; no semantic/cipher assertion.')
