import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());a=json.loads((HERE/'audit.json').read_bytes())
    assert a['status']=='PASS' and a['result_sha256']==sha(HERE/'result.json')
    text=f'''# N743: N742 reduces exactly to the68-symbol chart with odd E2action

**Constructive equivalence, not an UNSATcertificate:** under the same selected
four input-word hypotheses, the full N742necessary chart/type/prefix-parity
model is satisfiable iff the N740main68parity-coupled chart is satisfiable with
its E2self relative permutation odd. No actual chart/key/plaintext recovered.
N742's nativeINFEASIBLE remains uncertified. This gives a smaller proof target.

The previous full83extension and prefix additions can therefore be separated
without another heuristic fit: other than the required E2odd bit, all additional
slots and prefix parities can always be filled constructively. This statement
concerns these necessary models, not complete physical-history satisfiability.

## Necessity

Any full chart restricts to the68main labels. They must be normal off-diagonal
outputs, since diagonal+auxiliary capacity is11. Every one of35cells in
E2[40:75)belongs to that component. In the prototype each normal command is
odd, hence its E2relative permutation is odd. This part needs neither common
initial heads across panels nor an interpretation of the first symbol.
The stutter permutation is even and has canonical type1^6+3 or1^4+5by the
existing N740bound. Thus every full-model solution gives the stated main one.

## Sufficiency: explicit extension of ANY such main chart

Let q be any injected68main chart into72off-diagonal ordered9-card objects,
with compatible twisted card actions p0..p3, p0odd and p3even. The actual main
map1moves symbols, so p1cannot be identity. Outside that component the raw
equations are EXACTLY map1:50->71 and stutter14->14,48->48. Other outside
symbols have no equations in these four maps. The auditor derives this from
the full1036corpus, not from assumptions about their meaning.

1. Choose any card a moved by p1. Put50on diagonal(a,a),71on(p1(a),p1(a)).
   Diagonals relabel pointwise under both even and odd twisted actions.
2. Put14and48in the two fixed auxiliary slots (in increasing name order).
3. There remain4unused off-diagonal objects,7unused diagonal objects and11free
   eye labels. Select4of the free labels as normal and fill the4off-diagonal
   objects bijectively; fill the other7labels with unused diagonal objects.

This always completes all83objects and all raw map equations. It does NOTmean
that14/48are actual auxiliaries or50/71actual diagonal outputs. Their placement
is one convenient existence proof. No symbol-to-meaning inference is made.

It remains to satisfy prefix sign equations. Exhaust all330ways to select4of
the11free labels, with main68normal and14/48/50/71non-normal. Exact counts by
bitmask (E2/E4E5/E4W4/stutter bits0..3):
`{dict(sorted((int(k),v) for k,v in r['classifier_counts'].items()))}`.

All four needed masks1/3/5/7occur, since p0odd and p3even leave p1/p2parities
arbitrary. Lexicographic witnesses for extra normal labels:

* mask1:1,2,28,82
* mask3:1,2,27,52
* mask5:1,2,27,82
* mask7:1,2,28,52

Choose the witness matching signs(p0..p3), then perform step3. All four prefix
equations now hold. Types are invariant on every raw map component, auxiliaries
are static, and the canonical stutter bounds are unchanged. The optional
global coordinate-reversal gauge can be reinstated because reversal commutes
with the twisted action. This proves sufficiency, not just example success.

The same construction WITHOUT prefix constraints extends every main chart;
it only needs p1nonidentity. Thus the unassigned15labels are not an independent
obstacle here. The decisive new restriction of N742is the odd E2action.

## Verification and boundaries

Independent full raw-map/component/35normal-cell checks pass. The330classifier
table is reproduced with a separate bit-assignment enumeration.64abstract
fixtures (4parity profiles x2stutter types x8charts) extend/replay all83slots,
the synthetic main maps plus exact outside-edge pattern, and actual prefix
equations. These are ALGEBRAIClemma tests, not complete physical sources or
replacement ciphertexts. The general theorem follows from the uniform explicit
construction above, not from interpreting64examples as a universal key census.

Only753previous ledger facts/data already exposed; this is retrospective theory
verification. No optimizer, native search, language model, p-value, heldout
prediction or key count. The330counts are fillers for this chosen construction,
not the full386necessary classifications from N741or a plaintext-space measure.
No UNSATcertificate or false-alignment identification is supplied.

If a future certificate rejects the smaller odd-E2main model, the same-panel
necessity also rules out the specified parity-update prototype with independent
initial decks or an external first symbol, provided the same chart and four
input identities apply. This is a future conditional implication, not a current
certified exclusion. Arbitrary alternative updates need not toggle on normals.

Raw coordinates zero-based/header-inclusive/half-open; four windows unchanged.
ResultSHA256 `{a['result_sha256']}`.
AuditorSHA256 `{a['auditor_sha256']}`.
Exact corpus/code/prior-model hashes and fixture chart hashes are retained.
'''
    (HERE/'RESULTS.md').write_text(text,encoding='utf-8')
    ledger=ROOT/'ledger.csv';rows=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8'))))
    if not any(x['id']=='N743' for x in rows):
        scope=(f"Proved constructive satisfiability equivalence: N742all83chart+prefixsign iffN740main68twistedchart+p0odd (stuttereven). Onlyoutsideedges50->71/map1,14/48fixed; p1nonidentity permitsdiag50/71, aux14/48,fill4normal+7diag. All330fillers includeeveryrequiredmask1:46/3:38/5:38/7:46; 64abstractextensions+independentraw/component/table/action/prefix auditPASS. PlacementsNOTrecoveredlabels, countsNOTkeys. NativeN742stilluncertified/noactualchart/PT. ResultSHA256={a['result_sha256']}")
        with ledger.open('a',encoding='utf-8',newline='') as f:
            csv.writer(f).writerow(['N743','Constructive full-chart and prefix-parity reduction to odd E2','OBSERVED',scope,'experiments/twisted_extension_reduction/RESULTS.md','Smaller independently certified odd-E2main problem or compatible witness; no full-model time retries, claimed actual aux/diagonal identities, equivalence as UNSATproof, or synthetic lemma fixtures as physical recovery.'])
        manifest=ROOT/'SHA256SUMS.txt';old=manifest.read_text(encoding='utf-8');new,n=re.subn(r'(?m)^[0-9a-f]{64}  ledger\.csv$',sha(ledger)+'  ledger.csv',old);assert n==1;manifest.write_text(new,encoding='utf-8')
    print('N743 recorded; exact odd-E2 reduction, no UNSAT or plaintext claim')


if __name__=='__main__':main()
