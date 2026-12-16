"""Reviewed N78/N79 additions; original ledger bytes and other pins preserved."""
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
ledger=ROOT/'ledger.csv';old=ledger.read_bytes()
old_hash='f9a2206aee05479b1828a93287c712fd99374e950ebe55b820aefe19733973c2'
assert hashlib.sha256(old).hexdigest()==old_hash
assert b'N78,' not in old and b'N79,' not in old and old.endswith(b'\n')
n78=ROOT/'experiments/quin_metric_sources'
n79=ROOT/'experiments/interior_recency'
a=json.loads((n78/'audit.json').read_text());assert a['status']=='PASS' and len(a['context_anchors'])==14
b=json.loads((n79/'results/audit.json').read_text());assert b['status']=='PASS' and b['admitted'] is False
assert json.loads((n79/'results/input_guards.json').read_text())['real_validator_negatives']==2
index=json.loads((n79/'results/index.json').read_text())
for p,h in index['code_hashes'].items():assert hashlib.sha256((n79/p).read_bytes()).hexdigest()==h
rows=[
 ['N78','Bounded original quinary75percent metric source lookup and interior-insertion code lead','OBSERVED',
  'Fourqueries/onebatch;6HTTP200acquisitions539325bytes/3sourcechains. Original75percentmetric NOTLOCATED/notrefuted; A04column-duplicate shortestlengthfunction NOTisomorphmetric/notadopted. A05statistical broadexclusions/header/plaintextidentities NOTinherited. A06originalfixeddepthremove-insert CPcode ADMITTEDSPECIFICATIONONLY; reportedshortspuriousfit/largertimeout NOTlocallyreplayed, realbranchdropsfirstsymbols/cap30notlocalfacts. Targeted A03collision-patchpassagesonly/nohistoryimport. Independent6receipt-body/14context/twodamagedmetadataauditPASS; originalconsole16anchorcountwrong/savedlist14preserved. cp1252excerptfailure+same-sourceUTF8resolutionpreserved. ZEROsourceexecution/targetfits/decoder/creatorauth/solution;N79separatecompactrecoverymotivated.',
  'experiments/quin_metric_sources/RESULTS.md',
  'Obtain original exact metric/code or calibrate complete predictive mechanism; not another chosen percentage, copied source exclusions/header assumptions as facts, hosted authorship as developer authentication, or claimed source experiments as local replication.'],
 ['N79','Exact two-side recency compact interior-insertion CP full-key recovery capability','OBSERVED',
  'RECOVERYGATEFAILED:5eligibleplants UNKNOWN/noincumbent at60nativewall+30det limits;3prefixcoverage82/82/80 unchanged/no replacement. Shared83deck/allinsertiondepths via mirror/cap26/excludecenter/ordinaryfirstsymbols. NEWexactrecency+initialorder formula;10368tinykey-streams2592initialcenternegatives+64degree7keys192panels/5760cells PASS;32native4cardoracles16SAT16UNSAT+zero/quicklimits PASS. 5workersreapedexit0/319.740427processSecs/60.0257-60.0921nativeSecs;30,957variablesplant0, substantialbranching. Independenttwo-bank/priority/regeneration8288fullcells/input/runtime/process/hashauditPASS; originalassert-onlycorpusnegative disclosed, separate2realvalidatorguardnegativesPASS. NoN39/C04rewrites/Noitacipher-control-languagefits/foreignexecution/solution. LaterUSERauthorizeslongertime;N80separatelyfrozenfirstplant10minprobe DOESNOTrepairN79all8gate/coverage.',
  'experiments/interior_recency/RESULTS.md',
  'Independent calibrated identifying information/inference or explicitly separate user-authorized runtime-scaling diagnostic preserving this failed admission; not UNKNOWN as exclusion, compatibility as exact recovery, replaced coverage plants, masked fixtures, source statistics as historical mechanism, or green mechanics as solved plaintext.']]
stream=io.StringIO(newline='');writer=csv.writer(stream,lineterminator='\r\n');writer.writerows(rows)
new=old+stream.getvalue().encode();ledger.write_bytes(new)
manifest=ROOT/'SHA256SUMS.txt';prior=manifest.read_bytes()
before=(old_hash+'  ledger.csv').encode();after=hashlib.sha256(new).hexdigest().encode()+b'  ledger.csv'
assert prior.count(before)==1
manifest.write_bytes(prior.replace(before,after))
assert ledger.read_bytes().startswith(old) and manifest.read_bytes().replace(after,before)==prior
print('PASS: N78/N79 appended; prior ledger and other manifest bytes preserved.')
