import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());p=json.loads((HERE/'preflight.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes())
    assert r['complete'] and a['status']=='PASS' and a['result_sha256']==sha(HERE/'result.json')
    actual=r['actual'];assert actual is not None
    table='\n'.join(f"|{f['name']}|{f['status']}|{f['seconds']:.3f}|{f['branches']}|{f['conflicts']}|{' '.join(f['search_start_lines'])}|" for f in p['supplied']+r['phases']+[actual])
    text=f'''# N742: native contradiction with full chart and physical prefix parity

Actual nativeINFEASIBLE after{actual['seconds']:.3f}s. This is an uncertified
native rejection, NOTyet an independently proved exclusion. No message, actual
chart, physical key or language recovered. Positive controls and audit pass.

## Exactly what changed from N740

Same specific parity-coupled9-card recipe, all four hypothetical equal-input
windows. Assign ALL83labels bijectively to81ordered pairs including9diagonals
plus2static auxiliaries. Fit normal/diagonal/auxiliary types together, use every
raw mapped pair including those outside the68main component, and link each
relative card permutation's parity to normal-type counts in the two entry
prefixes. No free per-edge orientation bit or plaintext crib/alphabet cap.

These are TWOdeliberate additions relative to N740: all-label/type coupling and
physical prefix parity. No ablation isolates which addition produces the native
contradiction. Do not claim that the forced E2odd bit alone suffices.

All1036sole corpus cells are loaded. Map windows are raw0based/header-inclusive/
half-open E2[40:71)~[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50).
Their identical-input interpretation remains a hypothesis. Common reset and
consuming first symbols as ordinary commands are part of this prototype scope;
cross-panel prefix signs could change under a different header/initialization
rule. E2's same-panel35normal-cell odd-action deduction does not need that
cross-panel reset assumption. No omitted, truncated or substituted actual cells.

## Encoding and sound gauges

Inverse slot/label arrays make a complete83-object chart. A table derives card
coordinates and normal/aux flags. Static auxiliaries map to themselves; every
other output transforms by the card permutation, reversing coordinates iff its
EXACT inversion count is odd. Normal-type prefix sums modulo2must match that
same parity. Normal types are invariant on all observed map components; any
component larger than the n+auxnon-normal capacity is forced normal.

Stutter canonical types are derived per dataset from all card partitions using
fixed-total/fixed-forced-normal/noninvolutive bounds. For actual the remaining
types are1^6+3 and1^4+5; sources derive their own bounds. Auxiliary names sorted;
card conjugacy includes the induced parity-dependent coordinate reversal. No
physical initial head is additionally fixed. Supplied source charts are properly
conjugated to canonical stutter before binding, with harmless aux-name sorting.

This is still a necessary relative-chart/type/parity model, NOTa complete
ordered card-history model or a plaintext reconstruction. A formal contradiction
would reject this particular recipe/reset/readout and all four hypotheses
JOINTLY, not general parity readouts, XGAK, or the observed isomorphs themselves.

## Native outcomes and phase diagnostics

|Dataset|Status|Phase seconds|Branches|Conflicts|Search start|
|---|---|---:|---:|---:|---|
{table}

All full fits180s cap/16workers/seed742/no hints/first-feasible selection.
Unknown-chart controls reach compatible necessary charts, not necessarily the
generating physical key. Actual{actual['variables']}variables/{actual['constraints']}
constraints, native{actual['native_seconds']:.3f}s, search begins0.68s. This is
not a presolve-only timeout or a budget-limitedUNKNOWN. No larger rerun of this
terminal native search is justified; an independent certificate or an exact
scope/constraint diagnostic is the next useful work.

## Checks and limits

Twelve abstract n2full-chart fixtures exhaust all120charts each, counts
`{a['tiny_complete_chart_counts']}`. These test the group-action/type/parity
equations with one auxiliary, not an n2version of the n9pivot-update recipe.
Six generated common-word cases and six random cases; exact native outcomes
agree. Both full known N741physical-source charts are natively feasible after
conjugacy, then their unknown chart/type fits succeed under the same180s cap.

Source data are full1036physical histories/all83/no raw doubles/common opening/
four input ties and conditioned stutter repetition/topology. They are already
exposed and contain identity-loop/resync structure; their main components63/60
and other map patterns differ from actual68. No equal-difficulty/null-model/
significance or blind prediction claim. N741's independently checked full
histories are hash-bound; supplying known keys is separate from unknown fitting.

The independent auditor uses cycle-decomposition parity and its own complete
slot/action/prefix oracle, rechecks every fitted/supplied witness, conjugacy,
static aux, all actual data, components, stutter bounds and log/hash/settings.
It corrected its extra stutter-bound check for invalid random raw maps: such
fixtures are already rejected as nonbijective, so their arbitrary partial-map
bounds have no inference role. No solver/model change or search retry followed.
Audit PASSdoes NOTsupply a full-size UNSATcertificate.

ResultSHA256 `{a['result_sha256']}`.
AuditorSHA256 `{a['auditor_sha256']}`.
Exact input/source/model/code/log/fixed-key hashes retained in JSON receipts.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8'))))
    if not any(x['id']=='N742' for x in rows):
        scope=(f"SameN740specific9cardparity-coupledrecipe/commonreset/all4wordhypotheses/full1036, nowALL83chart/types/staticaux andN741physicalprefixsign equations. Source741000/1fixedconjugatedSAT.028/.045s, unknownchartsSAT5.676/2.947s; all180s16workersseed742. "
               f"ActualnativeINFEASIBLE{actual['seconds']:.3f}s872vars1309constraints1499649branches346082conflicts/search.68s, NOindependentUNSATcertificate. 12all120chartoracles/classsign-prefix/raw/witness/conjugacy/stutter/logauditPASS. No isolatedparity-onlycause/physicalhistory/PT/generalexclusion. ResultSHA256={a['result_sha256']}")
        with ledger.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N742','Complete parity-coupled chart with physical prefix signs','UNRESOLVED',scope,'experiments/full_twisted_prefix/RESULTS.md','Independent exact infeasibility certificate or scoped constraint diagnostic; no larger terminal search, native rejection as formal exclusion, all83extension/parity effects conflated, or changed initialization/hypotheses rewritten as original success.'])
        manifest=ROOT/'SHA256SUMS.txt';old=manifest.read_text(encoding='utf-8');new,n=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(ledger)+'  ledger.csv',old);assert n==1;manifest.write_text(new,encoding='utf-8')
    print('N742 recorded; native rejection pending independent proof')


if __name__=='__main__':main()
