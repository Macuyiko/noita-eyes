"""Register the independently checked, narrowly scoped N168 result."""
import csv,hashlib,io,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
a=json.loads((P/'audit.json').read_text());r=json.loads((P/'report.json').read_text())
assert a['status']=='PASS_HEADER_AFFINE_CERTIFICATE_AUDIT' and a['whole_target_family_excluded'] and a['damage_cases']==3
assert a['checker_sha256']==sha(P/'check.py') and a['inputs_sha256']==sha(P/'inputs.json') and a['report_sha256']==sha(P/'report.json')
assert a['certified_coefficients']['target']==list(range(83)) and a['certified_coefficients']['matched']==a['certified_coefficients']['global']==list(range(1,83))
assert len(r['records'])==248 and r['completed_coefficients']==list(range(1,83)) and not r['unrun_coefficients'] and r['stop'] is None
assert all(x['status']=='UNSAT' for x in a['summary'][2:]) and a['verified_nonzero_closed_nodes']==28518 and a['verified_zero_closed_nodes']==195876
actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert any(len(set(row[1:2*len(row)//3]))>37 for row in actual.values())
totals={name:sum(x['verified_closed_nodes'] for x in a['summary'] if x['name'].startswith(name+'_k')) for name in ('target','global','matched')}
text=f'''# N168: numeric header-affine clock family excluded within exact scope

All 83 coefficients contradict the actual body prefix under this model:

    q(c_m[b]) = p_m[b] + b + k*(h_m-h_0) mod83

Here q is an arbitrary shared permutation of the canonical 83 raw labels,
the carriers p belong to one arbitrary shared set S of at most 37 codes,
h_m is the literal numeric first trigram, and b=fullpos-1. The first cell
is external to the body cipher in this hypothesis. All nonzero common linear
body slopes and affine numeric header coefficients reduce to this normalized
family by rescaling q/S and absorbing the common offset. This argument requires
arbitrary q/S; it does not preserve a separately specified numeric/contiguous S.
The zero body slope cannot produce all 83 observed body-prefix labels from
at most37 carriers per panel, since a fixed panel phase is a bijective shift.

Coefficient0 reuses N167's actual proof, independently rechecked here under its
original 60million-test/750000-state/90second limits:195876 complete closed nodes.
All 82 nonzero coefficients were searched once each on actual, header-fixed
global relabelling, and one matched per-panel control. All246 are complete
UNSAT certificates, with no UNKNOWN/unrun cases. Closed nodes: actual
{totals['target']}, global{totals['global']}, matched{totals['matched']}; total28518.
All248 native case times sum to {sum(x['seconds'] for x in r['records']):.7f}s,
including the two positives. These timings exclude preparation, serialization,
and independent checking; they are receipts, not comparative benchmarks.

Budgets were frozen:20million union tests/250000states/60seconds per case,
10million completed nonzero proof-node safety checked between whole coefficient
triplets. No limit fired. Search logic differs from N166 only in occurrence
clock offsets; the checker verifies that source relationship literally.

The independent checker imports neither producer nor search. It rebuilds
literal occurrence sets directly from full coordinates, all rank pattern sets,
root gauge/anchor, every admissible branch and empty domain, child transitions,
memo state references, and complete root reachability. It also checks source,
input, producer and artifact hashes. Three damaged actual artifacts (phase,
pattern and branch) are rejected. Native test/state counts are bound receipts,
not independent re-execution of every rejected search operation.

Before the actual sweep,33 offset-aware n5 fixtures were compared with all120
permutations each:3960 exhaustive assignments, including a nontrivial injectivity
obstruction. The checker repeats these oracles and their proof checks. Fresh
compatibility positives at supplied k7/K26 and k31/K37 are both SAT. The former
returns a different prefix-compatible key with335/348 suffix codes supported;
the latter returns its generated q/S with348/348. These are compatibility
checks at supplied coefficients, not blind coefficient recovery or uniqueness.
Independent physical rotating-wheel reconstruction checks2054 source body cells.

Both controls fix all nine numeric header values. A global raw bijection is
therefore exact model invariance, not an independent negative or a p-value.
The matched control changes181 cells using per-panel bijections within equal
both-split count classes, fixes the N15 context glyphs and all header labels,
and preserves full/body prefix and suffix per-label histograms, within-panel
equality patterns, pinned contexts, and no doubles. It is not globally one
bijection. All nonzero coefficient budgets are identical across the three
datasets. Coefficient0 for the new matched control was NOT searched or claimed;
only the actual zero certificate is reused here.

All1036 actual symbols were loaded from data/corpus.json unchanged. Search
uses full[1:floor(2*n/3))679 cells; entire model body1027 cells; original348
suffix cells never enter search. Coordinates are zero-based/header-inclusive/
half-open, with the internal body-time conversion explicitly named. All actual
data were previously exposed; this is no untouched historical holdout. There
were no actual SAT witnesses to select or evaluate on the suffix.

The initial native tool output was truncated and its execution handle was lost.
The saved terminal report, all248 artifacts and absence of a live search process
were checked before auditing. No native case was restarted. One first checker
run mistakenly listed coefficient0 for both new controls; this unsupported
reporting extension was removed, then the complete checker was rerun. Native
inputs, results, search logic and budgets were unchanged.

This excludes only the stated canonical numeric header-affine clock family
with shared arbitrary q and <=37 carriers. It establishes neither a header's
function nor an encryption family. Nonlinear header maps, phases depending on
q(header), arbitrary independent phases, variable clocks, larger carrier sets,
and other encodings remain outside. Rejection of the matched control supplies
no special statistical evidence about the target. No language, meaningful
plaintext, historical key, authoring algorithm or solution has been recovered.

| Artifact | SHA256 |
|---|---|
'''
for name in ('PROTOCOL.md','prepare.py','search.py','inputs.json','run.py','report.json','preflight.json','check.py','audit.json'):
    text+=f'| {name} | {sha(P/name)} |\n'
text+='| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n'
(P/'RESULTS.md').write_text(text,encoding='utf8')
ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N167'
scope='EXCLUDEDONLYcanonical83reading/sharedarbitraryq/S<=37/bodylinearclock/numericHEADERaffinephases:ALL83coefficientsUNSAT. k0N167proof195876nodesindependentlyRECHECKED/originalbudget;nonzero82target+82headerfixedglobal+82matchedALLcomplete/28518closednodes/noUNKNOWN-unrun. Full1036loaded/bodyprefix679/full[1:floor2n/3)/b=fullpos-1/suffix348unused/previouslyexposed. Identical20m250k60spercase/global10mnodecapnotfired/248nativecases/1.0053867sumsecondsEXCLUDESserialization-check. Freshsuppliedk7K26SATspurious335suffix/k31K37SATtrue348NOTblindk-uniqueness. Independentliteraloffsetsets-ALLrankbranch-emptydomain-memo-rootcoverage/3960tinyq33fixtures/2054physical3damagesPASS. HeaderfixedglobalexactinvarianceNOTnegative;matched181changes/non-global/bothsplithists-contexts-equality-nodoublesfixed/NOcontrolk0claim-pvalue. Lostnativehandleafteroutputtruncation/terminalartifactsfound/NOrestart;checkercontrolk0reportingoverreachremoved+FULLrerun/nativeunchanged. NOarbitraryphases-qheader-nonlinearheaders-variableclocks>=38otherencodings-language-key-solution. AuditSHA256'+sha(P/'audit.json')+'.'
entry=['N168','Exact numeric-header affine phase rank-union feasibility','OBSERVED',scope,'experiments/header_affine_phase/RESULTS.md','Distinct independent phases, q(header), nonlinear header/state or identifying construction evidence; not numeric-affine<=37clock again, controls as statistical significance, compatibility as recovered key, or larger support as established plaintext alphabet.']
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(entry);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
for line in pins.splitlines(keepends=True):
    if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
    updated.append(line)
assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N168; puzzle remains unsolved.')
