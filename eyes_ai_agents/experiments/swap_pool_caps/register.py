"""Register bounded graph certificates and exact policy scope."""
import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text());assert a['status']=='PASS_SWAP_POOL_CAP_AUDIT' and a['checker_sha256']==sha(P/'check.py') and a['report_sha256']==sha(P/'report.json') and a['receipt_sha256']==sha(P/'binary_receipt.json')
    assert len(r['records'])==340 and a['known_fixtures']==96 and a['source_body_cells']==98304 and a['certificate_edges']==118416 and a['transported_edges']==59208 and a['damage_cases']==3
    target=[c for c in r['records'] if c['name']=='actual'];assert len(target)==170 and all(c['status']=='NO_LE_30_POOLS' and len(c['clique'])==31 for c in target if not c['bag']) and all(c['status']=='UNKNOWN' for c in target if c['bag'])
    text='''# N177: fixed cyclic slot-pool cap30 excluded; reshuffled pools remain UNKNOWN

All85 actual framing/head branches have explicit31-label incompatibility
cliques for fixed cyclic homophone selection after their physical swap
normalization. This excludes ONLY the specified <=30-class fixed-cycle pool
policy combined with those swap/framing models. No language or plaintext
alignment was fitted. The reshuffled-round policy remains UNKNOWN in every
branch: failure to find31 is not compatibility or a complete-key witness.

| Framing | Actual branches | Fixed-cycle clique | Reshuffle clique lower bound |
|---|---:|---:|---:|
| N173 header-selected pivot | 1 | 31 | 22 |
| N174 fixed top, first IV swap, unknown initial top | 83 | 31 each | 21..24 |
| N175 metadata then visible state field | 1 | 31 | 22 |

These are slot labels under the assumed model, not observed plaintext letters.
SEMANTICS.md proves the pair-projection conditions and31-clique pigeonhole
bound. Fixed cycle order/phase may vary arbitrarily per panel; singleton and
unbounded pool sizes are allowed. In the variable-pivot model, each panel first
removes its pivot from pools, and pair tests skip any unavailable member.
The exclusion therefore does not rely on wrongly requiring the pivot to emit.

Each graph receives at most83 deterministic greedy starts, stopping at31;
no expanded maximum-clique, chromatic or full pool enumeration was attempted.
The certificates record original full positions of the incompatible projected
repeats for EVERY pair of each selected clique. report.json retains all340
actual/control graphs' hashes, clique searches and endpoint certificates.
The first cyclic certificate pair0/1 is grounded at panel E1 full[32] and[44]
with no other member of that pair between them in the derived projection.
This is a conditional slot-stream fact, not a raw-symbol or plaintext claim.

One seed177101 global relabeling receives the same85-branch/two-policy graph
and greedy budget. All85 cyclic branches exclude<=30 there too; all85 shuffle
branches remain UNKNOWN. This is ONE equivalent invariance control, not a
statistical negative, independent replication, pvalue or new evidence of meaning.
The checker independently reconstructs all control graphs and transports59208
actual clique edges through the relabeling, without requiring greedy tie-order
outputs to be invariant.

Correctness positives:96 fresh known physical fixtures,16 for each of3framing
and2policy combinations, K26/27/29/30,98304 body cells. They use real initial
decks and physical pivot/IV/state updates. A true supplied pool coloring has no
intra-pool graph edge in every fixture, so the31-clique method falsely excludes
none. Source decoder-key hashes are exactly[C,pools]; per-panel encoder cycles,
phases, bags and random class sequences are reproducible from seeds/code and
class-sequence hashes. These are known-key decision checks, not blind recovery.

Independent checker imports no producer/model, uses actual card lists and
position lookups for every candidate head, and checks full-history prefix
continuity, source RNG/keys/class hashes, all graph hashes/greedy budgets and
118416 recorded certificate edges. Three damaged clique/endpoint/branch-coverage
artifacts are rejected. Binary2047 words through length10 and all1099 graphs
through5vertices verify pair conditions and clique lower bounds against explicit
generators and exact tiny oracles. The3-vertex clique negative is checked too.

Preflight limitation: the original binary preflight tested an equivalent helper,
not the actual producer witness function. A SEPARATE POST-RUN receipt covers
the actual witness outputs on ALL2047 words; the independent checker rebuilds
every outcome/endpoint and matches its rolling hash. The report/run/model were
not edited or rerun. This supplement is not described as preflight validation.
Native stdout truncation occurred on final poll, but the process returned exit0;
the complete terminal report and its hash are authoritative. No restart occurred.

All1036 actual raw symbols remain in sole data/corpus.json. Graphs use original
prefix full[1:floor(2*n/3))679 for N173/N174, or full[2:cut)670 for N175. Raw
positions are zero-based/header-inclusive/half-open. The suffix is not used to
select edges/cliques or change budgets. Physical decoding is checked continuously
through the full stream, not reset at the cut. All actual data were previously
exposed; no historically untouched test or independent authorship is claimed.

Outside scope: >30 classes, general random homophone selection, changing pools,
extra state updates, other encodings/framings, and more general deck ciphers.
Reshuffled pools are UNKNOWN, not excluded; N120's old incomplete enumeration
is unchanged. No mechanism/key/plaintext/language or solution is established.
No network, game/foreign-code execution, external contact or legacy framework.

| Artifact | SHA256 |
|---|---|
'''
    for n in ('PROTOCOL.md','SEMANTICS.md','model.py','run.py','report.json','receipt.py','binary_receipt.json','check.py','audit.json'):text+=f'| {n} | {sha(P/n)} |\n'
    text+='| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n';(P/'RESULTS.md').write_text(text,encoding='utf8')
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N176'
    scope='ExactconditionalNO<=30FIXEDCYCLICinitial-slotpools AFTERspecifiedswaps:31cliquesforN173variablepivot1/N174IVfixedtopALL83unknownu/N175visiblestate1. ArbitraryC/ordergauge;singleton-anysizes/perpanelarbitrarycycleorder-phase;variablepivotpool-minus-h/skipunavailablepairpanels. Reshuffle-roundpolicies ALL85UNKNOWN/cliquelower21..24NOTpartition/exclusion. ONEglobalrename85x2SAMEbudget/invarianceNOTstatistical. ALL340graphs/max83greedystarts-stop31/118416edgecertificates59208transported/96knownphysicalfixtures98304bodycells2047binary1099tinygraphs3damagesindependentPASS. PREFLIThelpergap supplementedPOSTRUNactualwitnesscomplete2047rollingreceipt/notpretendedpreflight/notrerun. Solefull1036/original679or670prefix/no suffixgraphselection/previouslyexposed. NoLM-letters-key-meaning/language-generalcipherexclusion/solution. AuditSHA256'+sha(P/'audit.json')+'.'
    row=['N177','Cyclic and reshuffled homophone-pool pair bounds after physical swap normalization','OBSERVED',scope,'experiments/swap_pool_caps/RESULTS.md','Identifying construction evidence or separately justified different surviving emission/advance rule; not shuffle UNKNOWN as exclusion/compatibility, invariant relabelings as statistics, fixed-cycle scope as all homophony, or larger heuristic budget as a rewritten test.']
    buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
    for line in pins.splitlines(keepends=True):
        if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
        updated.append(line)
    assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
    ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N177: fixed-cycle cap30 scoped exclusions, reshuffle UNKNOWN; unsolved.')
if __name__=='__main__':main()
