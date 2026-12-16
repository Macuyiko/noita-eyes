import csv
import hashlib
import io
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]
base=Path(__file__).resolve().parent
result=json.loads((base/'result.json').read_text()); audit=json.loads((base/'audit.json').read_text())
assert result['complete'] and audit['status']=='PASS'
digest=hashlib.sha256((base/'result.json').read_bytes()).hexdigest(); assert digest==audit['result_sha256']
table=[]
for p in result['phases']:
    phase=p['phase']; fits=[r['fit'] for r in phase['trace']]
    table.append(f"|{p['name']}|{phase['status']}|{phase['seconds']:.3f}|"+', '.join(str(f['search_start_seconds']) for f in fits)+'|'+', '.join(str(f['branches']) for f in fits)+'|'+', '.join(str(f['conflicts']) for f in fits)+'|')
text=f'''# N724: global relative-card power counts

**{audit['actual_verdict']}. No actual key, chart or plaintext recovered.**

Same N721 full1036 moving-triple model and four hypothetical input-word ties.
The geometric master now uses the N723 exact induced-cycle completion types:
for each relative card permutation p, compute p^d for d1..9, count fixed
cards of every power, and require the corresponding count vector for one
permitted type. These are logically necessary global constraints, not a new
construction or assumed plaintext. All inputs previously exposed.

One geometry is not a physical key. Same complete4320-frame replay and maximum
eight full charts per phase as N721. Its inactive-filler completion limitation
is intentionally preserved, not repaired after evaluation. No cap/UNKNOWN
excludes. Corpus sole data/corpus.json1036; raw0based/header-inclusive/half-open.
Four input-word hypotheses E2[40:71)~[75:106), E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105), E1[34:50)~W1[34:50). No header function established.

## Results

|Phase|Status|Phase seconds|Search starts (s)|Branches|Conflicts|
|---|---|---:|---:|---:|---:|
'''+ '\n'.join(table)+f'''

Seed724,16workers,no hints/default presolve, nominal180s per actual/control
phase including validation. Both exposed N718 full physical sources unchanged;
each control's cycle types derived by the same exact rule, without its true key.
They contain less stutter fixed-point information than actual (N723), so timing
differences cannot be attributed solely to this encoding. Driver {result['seconds']:.3f}s.
Both unknown physical recovery controls passed: {audit['both_recovery_controls_pass']}.
No runtime escalation, hidden language objective or exclusion from timeouts.

Preflight16 n5fixtures8SAT8UNSAT,30supplied full-card-cycle charts and both
full physical supplied-source chart bindings PASS. Supplying truth validates
bindings only, not recovery. Independent audit checks all allowed type tables
through cycle-index inventories/packing, output action power counts, raw token
maps, native diagnostics/hashes and complete positive forward/inverse physics.

Two pre-evaluation implementation issues were corrected before any actual or
unknown-control search: a local list shadowed the fixed-chart parameter;
a preflight assertion incorrectly assumed the full triple-cycle inventory
uniquely identifies the card cycle type. Distinct card types can share that
inventory. The corrected test still requires all30 supplied-chart output
actions to have their exact generating type; model semantics were unchanged
by that assertion fix. Historical N721/N723 receipts remain unchanged.

Exact input/model/code/key/log hashes are in result.json/per-fit receipts.
Result SHA256 `{digest}`; auditor `{audit['auditor_sha256']}`;
independent cycle-audit helper `{audit['independent_cycle_auditor_sha256']}`.
The helper is small current-workspace code; no old workspace code executed.
Read PLAN.md for the pre-evaluation model, budget and gate. Commands:
`uv run --no-project --with ortools==9.15.6755 python -B experiments/moving_triple_cycle_recovery/run.py`
and stdlib `audit.py`.
'''
(base/'RESULTS.md').write_text(text,encoding='utf-8')
ledger=ROOT/'ledger.csv'; rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8-sig')))); known={r['id'] for r in rows}
entries=[('N724','moving_triple_cycle_recovery','Explicit global card-power cycle counts in moving-triple recovery',
          'SameN721full1036/fourwordhypotheses/commonchart and4320frame validation8chart cap; exact N723cycletypes enforced using p^d fixedcardcounts d1..9. Seed72416workers nominal180s equalactual+N718sources. Inconclusive unknownkey recovery/no actualkey/exclusion; perphase native diagnostics recorded.16tiny30suppliedcyclecharts2fulltruthbindings independentpower/cycle-index/packing/physicsauditPASS. Knowninactivefiller limitation unchanged. ResultSHA256='+digest,
          'Explicit canonical action cases from proven geometry gauge, preserving all physical frames and replacing old gauge; no unchanged runtime/encoding retries or timeout exclusions.'),
         ('N725','triple_stutter_gauge','Nine canonical stutter actions under initial-blank-preserving geometry gauge',
          'ConditionalN723types1^6+3/1^5+4 have924placements168/756. CompleteH=S3xS6conjugacy splits4+5=9orbits; all924members,7generators andindependent9!necklaces plus9x4320conjugates/stabilizersPASS~0.006sproducer. Geometry-only gauge; full initialheadidentity physicalmodel has no suchresidualgauge. Nochart/key/PT. Replacing oldfullcolumn gauge REQUIRED before imposingcanonical action; retain4320physicalframes.',
          'Separately frozen uniform canonical-action geometry inference with centralizer-safe gauge and full physical replay; not nine keys, both incompatible gauges together, or generic physicalmodel gauge.')]
for ident,folder,title,scope,revisit in entries:
    b=ROOT/'experiments'/folder; a=json.loads((b/'audit.json').read_text()); d=hashlib.sha256((b/'result.json').read_bytes()).hexdigest(); assert a['status']=='PASS' and a['result_sha256']==d
    if ident in known: continue
    stream=io.StringIO(newline=''); csv.writer(stream,quoting=csv.QUOTE_ALL,lineterminator='\r\n').writerow([ident,title,'OBSERVED',scope+((' ResultSHA256='+d) if ident=='N725' else ''),f'experiments/{folder}/RESULTS.md',revisit])
    with ledger.open('a',encoding='utf-8',newline='') as f: f.write(stream.getvalue())
    print(ident,d)
manifest=ROOT/'SHA256SUMS.txt'; content=manifest.read_text(); d=hashlib.sha256(ledger.read_bytes()).hexdigest()
content,count=re.subn(r'(?m)^[a-f0-9]{64}(?=  ledger\.csv$)',d,content); assert count==1
manifest.write_text(content,encoding='utf-8',newline='\n')
