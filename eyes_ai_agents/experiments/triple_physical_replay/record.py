import csv
import hashlib
import io
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    result=json.loads((HERE/'result.json').read_text());audit=json.loads((HERE/'audit.json').read_text())
    assert result['complete'] and audit['status']=='PASS' and audit['result_sha256']==sha(HERE/'result.json')
    actual=result['results'][0];assert actual['valid80_frames']==actual['relaxed83_retained_word_frames']==0
    charts=[hashlib.sha256(json.dumps(r['chart'],separators=(',',':')).encode()).hexdigest() for r in result['results']]
    table='\n'.join(f"|{r['name']}|{r['valid80_frames']}|{r['relaxed83_retained_word_frames']}|" for r in result['results'])
    text=f'''# N733: the surviving geometry chart fails complete physical replay

**The frozen N730actual delete1 chart is NOT a physical key. Every one of4320
common initial head frames fails; even the83move relaxation fails the retained
whole-word equalities. This rejects that chart, not the surviving-policy family.**

The actual chart/key parameters were frozen before this test. Retained input
word hypotheses0/2/3: E2[40:71)~[75:106),E4[69:102)~W4[72:105),
E1[34:50)~W1[34:50). Word1(E4~E5) is dropped only as an explicit hypothesis,
not a claim about historical plaintext. All1036sole data/corpus.json processed.
Raw0based/header-inclusive/half-open, rawfirst treated as ordinary emissions.

|Fixed chart|Valid80command initialframes|83move retained-word initialframes|
|---|---:|---:|
{table}

Every panel's head becomes independent of initial order after5..9moves for
the actual chart, before all repeated-word entry points. Thus different common
or per-panel initial head orders cannot repair this chart's entry-word failures.
This is a chart-specific result, not an initial-state exclusion for the family.

The retained windows have common input suffixes only after trimming their first
4,10,3positions respectively for this chart. These are descriptive diagnostics,
not new fitted alignments or a repaired success. Droppedword1has no nonempty
common input suffix under the tested chart. No letter mapping/plaintext claimed.

## Exact frame coverage and independent verification

Producer propagates head-order->initial-frame-bitmask groups. Known identity
triples stably partition the heads, often merging many states. Legality masks
cover ALLcells; command partitions compare EVERYaligned word cell. Illegal80
frames are propagated only to calculate the separately labelled83move
relaxation and never re-enter the80validity mask. No beam/search/truncation.

Independent auditor reconstructs states by stable sorting each initial frame
by newest-first membership-history tuples, not by merging transition states.
For a pair of cards, its most recent differing membership bit decides order;
ties keep initial order. Distinct histories imply permanently forgotten initial
order. All135360small n4/5head/word cases pass; an independent11620pair-history
check agrees. Initial preflight caught oldest-first integer priority in the
first implementation; corrected before any target/source evaluation. The model
and target parameters were not changed after a target failure.

Both full true source head frames survive, and all2072known source commands
are recovered exactly. Their legal frame counts1860/2410are ambiguity in the
initial frame, not recovered source-key uniqueness. Three full identity-frame
83move forward/decode/inverse paths cover3108cells, with known-source and
surviving-frame80replays additionally checked. An83move code check is not an
80move key or evidence for the historical mechanism.

Complete deterministic analysis {result['seconds']:.3f}s,60s/dataset budget;
no cap hit, no native optimizer, language or candidate fitting. All inputs/key
and data previously exposed; no blind prediction or statistical significance.
Both commands and independent auditor exit0. No decryption or full key found.

## Exact receipts

Actual chart SHA256 `{charts[0]}`;
source0chart `{charts[1]}`; source1chart `{charts[2]}`.
Full native model/witness/key/source/corpus/code file hashes in result.json.
ResultSHA256 `{audit['result_sha256']}`;
auditorSHA256 `{audit['auditor_sha256']}`.
Commands: `uv run --no-project python -B experiments/triple_physical_replay/run.py`
and the adjacent `audit.py`. Read PLAN.md. No old workspace executable dependency.

The next fitting model needs actual prefix head-order constraints at word entry,
plus physical input legality. Partial triple maps alone are insufficient. Adding
those constraints to the already rejected0/1/3policy cannot rescue it; the only
current surviving candidate policy is the explicitly hypothetical0/2/3geometry.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8-sig'))))
    if 'N733' not in {r['id'] for r in rows}:
        scope='FrozenN730actualdelete1chart failsALL4320commoninitialHframes andeven83move retained0/2/3wordequalities; allheadsforgetinitialorder5..9moves, prewordentry. Chart-specificnotfamilyexclusion. Retained commonsuffixesonlyafter4/10/3trim descriptiveNOTnewpolicy. Exacthead->framebitmask fold vsindependentnewest-historysort auditPASS,135360smallheadwords11620pairchecks; pretarget bitprioritybugcaught/fixed. Bothfulltruecontrols1860/2410legal80frames recoverall2072commands;3108identityfull83fwd/decode/inverse. No key/PT. ResultSHA256='+audit['result_sha256']
        stream=io.StringIO(newline='');csv.writer(stream,quoting=csv.QUOTE_ALL,lineterminator='\r\n').writerow(['N733','Complete physical replay rejects surviving triple geometry chart','OBSERVED',scope,'experiments/triple_physical_replay/RESULTS.md','Couple true prefix entry-head order and full80move legality in next fitter under explicit surviving0/2/3hypothesis; not arbitrary geometry chart enumeration or discarded leading mismatches as plaintext alignment.'])
        with ledger.open('a',encoding='utf-8',newline='') as f:f.write(stream.getvalue())
    manifest=ROOT/'SHA256SUMS.txt';content=manifest.read_text();content,count=re.subn(r'(?m)^[a-f0-9]{64}(?=  ledger\.csv$)',sha(ledger),content);assert count==1
    manifest.write_text(content,encoding='utf-8',newline='\n');print('N733',audit['result_sha256'])


if __name__=='__main__':main()
