import csv
import hashlib
import io
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[2]


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()


def load(folder,name='result.json'): return json.loads((ROOT/'experiments'/folder/name).read_text())


def main():
    a26=load('canonical_triple_action','audit.json'); r26=load('canonical_triple_action')
    a27=load('triple_action_cnf','audit.json'); r27=load('triple_action_cnf')
    a28=load('triple_action_rup','audit.json'); r28=load('triple_action_rup'); replay=load('triple_action_rup','recheck.json')
    assert all(a['status']=='PASS' for a in (a26,a27,a28)) and replay['status']=='ALL_NINE_CHECKED'
    assert replay['checker_sha256']==sha(ROOT/'experiments/triple_action_rup/checker.py')
    assert replay['source_result_sha256']==a27['result_sha256']
    assert all(c['verification']['status']=='CHECKED_RUP_UNSAT' for c in replay['cases'])
    for folder,a in [('canonical_triple_action',a26),('triple_action_cnf',a27),('triple_action_rup',a28)]:
        assert a['result_sha256']==sha(ROOT/'experiments'/folder/'result.json')
    rows26=[]
    for p in r26['phases']:
        phase=p['phase']; rows26.append(f"|{p['name']}|{phase['status']}|{phase['seconds']:.3f}|"+', '.join(str(t['fit']['search_start_seconds']) for t in phase['trace'])+'|')
    text26='''# N726: canonical-action geometry returns native infeasibility

**Native result, with failed physical recovery gate. N728 later certifies the
necessary projection by a separate encoding and checked proofs.**

Same shared84-triple moving-blank model, full1036raw corpus transport and four
hypothetical equal-input words. Replace full chart-column lex ordering with a
canonical LAST relative action under H=S3xS6 preserving012. Do not impose both
gauges. All9! actions grouped by binary cycle-necklace multiset yield233orbits;
actual's admitted stutter types select exactlyN725's nine representatives.
Independent H-generator closure checks all362880 actions and all233classes.
Controls receive their own admitted actions, not actual's two cycle types.

|Phase|Result|Phase seconds|Native search starts(s)|
|---|---|---:|---|
'''+ '\n'.join(rows26)+f'''

ActualINFEASIBLE native72.909s,799151branches150826conflicts;16workersseed726,
180snominalphase/nohints. Source718000timesout. Source718001finds four geometric
charts; all fail complete4320-frame physical validation, then timesout. Neither
unknown physical key recovered. Hence this frozen run's own exclusion gate
fails, and its verdict remains INCONCLUSIVE_NO_EXCLUSION. N721's arbitrary
inactive-filler completion limitation and residual gauge duplicates remain.

16n5fixture verdicts,30supplied whole-action charts and both properly conjugated
full physical source-chart bindings pass. Independent audit verifies rawmaps,
canonical tables, card cycle types/powers, fullphysical replays/reverse paths
and every recorded frame rejection. Supplying charts is not unknown recovery.

Raw0based/header-inclusive/half-open: E2[40:71)~[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50). No header/language/key established.
All inputs exposed. Exact hashes/logs in result.json and per-fit JSON; result
SHA256 `{a26['result_sha256']}`, auditor `{a26['auditor_sha256']}`.
Read PLAN.md; no old workspace executable dependency. Independent audit and
baseline verify pass. No actual key, plaintext or cipher identification.
'''
    (ROOT/'experiments/canonical_triple_action/RESULTS.md').write_text(text26,encoding='utf-8')
    table27='\n'.join(f"|{p['name']}|{p['status']}|{p['seconds']:.3f}|{len(p['cases'])}|" for p in r27['phases'])
    text27=f'''# N727: independent Boolean encoding, nine UNSAT proof artifacts

**All nine actual cases solverUNSAT. This run's original Python proof checker
certifies six and times out on three; certification remains incomplete here.**

Independent one-hot chart on84three-subsets of9cards, exactlyone rows/columns,
rootq0=012. Membership bits channel each triple; three unknown card generators
have bijective one-hot rows/columns and guard both directions of membership
equality. The last action is fixed to one ofN725's nine complete representatives.
No old column gauge, CP-SAT elements, card-power counts, physical heads,
80command/alphabet restriction or language objective is used. This is a
necessary geometry relaxation, not a full physical key model.

Every actual CNF has22431variables/121579clauses. All nine reject and produce
complete saved DRUP proofs,663932total lines including deletion lines. Solver
Glucose4/PySAT1.9.dev22, maximum16parallel case processes. Cases run in fresh
2/8/32/128s rounds, global180sphase budget; no search hints/key exposure.

|Phase|Verdict|Phase seconds|Canonical cases|
|---|---|---:|---:|
{table27}

Phase times include Windows process startup, queued CNF construction/writes and
shutdown, which overrun the nominal cap (especially source0). Source1's case174
gives an independently checked UNKNOWN-CHART GEOMETRY witness, not the true
source key or a full physical key. Source0 remainsUNKNOWN; no exclusion there.
Both supplied full physical positive assignments satisfy every Boolean clause
after correct root-preserving conjugation. All2072physical source cells replay.

Independent audit regenerates every relevant CNF with formula-based variable
indices, checks320tiny semantic cases by exhaustive charts/actions plus an
independent Minisat backend, and exhausts43690counter truth assignments. All
checks pass. SourceSAT witness satisfies every clause and all original maps.

Original pure-Python RUP checker: six complete proofs pass; cases0/2/4 stop
at300s after52925/56094/72890lines. No invalid inference found, but the remaining
steps are unverified here. NativeUNSAT or two-solver agreement is not itself a
checked certificate. N728 separately checks exactly these same saved artifacts.

The execution wrapper eventually reported exit1 after complete phase receipts
were written; cause was not established. No clean driver-exit claim is made.
The independent semantic audit exits0, and the later backend-free sequential
certificate replay is separately recorded in N728. Frozen receipts unchanged.

Sole actual data/corpus.json1036 retained; selected word maps are necessary
constraints, not replacement data. Raw0based/header-inclusive/half-open:
E2[40:71)~[75:106),E4[58:90)~E5[59:91),E4[69:102)~W4[72:105),
E1[34:50)~W1[34:50). Shared initial board including blank; headers treated as
ordinary emissions. Input word equalities remain hypotheses, not CTfacts.
All data exposed; no prediction/significance/plaintext/key or historical claim.

Exact input/source/CNF/proof/model hashes in result.json/per-case receipts;
resultSHA256 `{a27['result_sha256']}`;
auditor `{a27['auditor_sha256']}`;
independent CNF regenerator `{a27['cnf_regenerator_sha256']}`.
Read PLAN.md. No old workspace code executed; small current RUP helper copied
locally and hash-pinned. No completed formal exclusion claimed by this run alone.
'''
    (ROOT/'experiments/triple_action_cnf/RESULTS.md').write_text(text27,encoding='utf-8')
    table28='\n'.join(f"|{r['index']}|{r['verification']['proof_lines']}|{r['seconds']:.3f}|" for r in r28['cases'])
    text28=f'''# N728: certified shared-board nine-card triple obstruction

**All nine cases independently checked by reverse unit propagation (RUP).
The common-initial-board moving-triple geometry cannot satisfy all four
hypothesized equal-input words. This is not a solution of Eyes.**

## Exact scope and logical chain

Assume83distinct tiles plus blank occupy84unordered triples of9card identities,
with one shared initial tile/blank layout. Emissions move a tile to the previous
blank by swapping. An ordered9-card head identifies the current blank by its
first3card identities, and an identical input word applies the same sequence
of fixed position permutations. Thus the two head histories differ by one
fixed card permutation throughout a repeated word. Literal output swaps
determine initial-slot token maps; their static triple chart must realize all
four maps through S9card permutations.

N723's exact cycle inventories leave only1^6+3 or1^5+4 for the stutter. N725/726
certify that all924placements reduce to nine root012-preserving action cases.
N727 gives an independent Boolean encoding for each case. An independently
regenerated CNF has no solution exactly when that fixed-case geometry has none.
The saved Glucose proofs add only clauses checked as consequences by RUP,
culminating in contradiction. All nine proofs now pass.

The contradiction already holds WITHOUT restricting input alphabet size,
stable-extraction move recipes, common initial head ORDER, or full physical
prefix histories. Different initial head orders alone cannot repair this
necessary geometry. Other initial tile layouts per message, different header
semantics, different carrier/readout rules or different equal-input policies
are outside the proof. Observed isomorphs remain observations; this does not
establish that any particular equal-plaintext interpretation is true or false.
General GAK/XGAK and the historical Eyes mechanism are not excluded.

## Certificate verification

Same nine DIMACS/DRUP artifacts asN727; no refit, changed clauses, new native
search or enlarged proof budgets. New array-based watched-literal checker
compiled by Numba, with no SAT backend called during proof verification. Ignore
deletions while retaining only original/previously validated clauses; negate
each proposed learned clause and require a unit-propagation contradiction,
then roll back temporary assumptions. Require explicit empty clause or initial
unit conflict.500000line/300s cap per proof; all finish below both.

|Case|Proof lines including deletions|Four-thread verification seconds|
|---|---:|---:|
{table28}

Total {r28['seconds']:.3f}s including calibration; NumPy{r28['numpy']},
Numba{r28['numba']},llvmlite{r28['llvmlite']}. Exact JIT cache hashes are recorded.
The original Python checker independently agrees on six entire proofs.
Before saved-proof evaluation,256random small CNFs were exhaustively checked
for satisfiability and compared with both proof checkers, plus invalid-proof
and non-unit contradiction controls. Post-evaluation independent audit exhausts
27525local RUP inference queries using naive repeated clause scans, agreeing
with the compiled watched-literal checker. No inference discrepancy found.

N727's independent semantics audit also passes:320tiny chart/action cases,
43690counter assignments, both full2072-cell physical positive assignments and
one unknown source geometry witness. Unknown recovery of the second source
still fails; the exclusion here rests on explicit checked logical certificates,
not on a timeout or a recovery-based statistical inference. N727's original
proof-verifier failure remains recorded unchanged.

The parallel driver execution wrapper reported exit1 after writing all checked
receipts. To resolve reliance on that exit status, a separate sequential replay
with no SAT backend/thread pool regenerated and checked ALLnine proofs again,
finishing in {replay['seconds']:.3f}s. See recheck.json/recheck.py. The independent
auditor and clean sequential command both complete successfully; no failed
wrapper status is used as proof evidence.

## Inputs and boundaries

Sole actual corpus data/corpus.json1036; all retained, while four selected
relations are a necessary subset of constraints. Raw0based/header-inclusive/
half-open: E2[40:71)~[75:106),E4[58:90)~E5[59:91),
E4[69:102)~W4[72:105),E1[34:50)~W1[34:50). Raw first symbols were processed
as ordinary emissions from a shared initial board. All data previously exposed;
no blind prediction, language, crib, recovered key, message or game authorship.

ResultSHA256 `{a28['result_sha256']}`;
auditor `{a28['auditor_sha256']}`;
semantic-auditSHA256 `{a28['semantic_audit_sha256']}`;
sequential-recheckSHA256 `{sha(ROOT/'experiments/triple_action_rup/recheck.json')}`.
Every original/proof SHA256 is in per-case receipts. Checker, code, input,
compiled-cache and canonical-coverage hashes are recorded. Read PLAN.md.
No old workspace executable dependency. Future work should distinguish which
assumption fails; adding physical constraints to this same rejected projection
cannot rescue it. The puzzle remains unsolved.
'''
    (ROOT/'experiments/triple_action_rup/RESULTS.md').write_text(text28,encoding='utf-8')
    entries=[('N726','canonical_triple_action','Canonical S9 relative-action geometry with complete head-frame validation',
              'Replace oldfullcolumn gauge by233H=S3xS6canonical actions (actual9), complete362880orbit audit. ActualnativeINFEASIBLE73.005s16workersseed726799151branches150826conflicts search2.02s. Source0UNKNOWN180.755;source1fourgeometrycharts/all4320framesreject thenUNKNOWN180.502; physicalrecoverygateFAILED noexclusioninthisrun.16tiny30suppliedactioncharts2fullphysicalknowncharts/auditPASS. Knowninactivefill/residualgauge limits preserved.',
              'Independent exact proof of necessary geometry, not unchanged time/physicalprefix tightening on nativeUNSAT or failedcontrols as exclusion.'),
             ('N727','triple_action_cnf','Independent one-hot S9 triple geometry and saved DRUP proofs',
              'Actual9canonicalcase CNFs each22431vars121579clauses allGlucose4UNSAT;663932prooflines. Max16caseprocesses2/8/32/128rounds nominal180phase. Actual67.367s/source0UNKNOWN204.396overrun/source1SATgeometrycase17439.455s, notfullkey. Independent320tiny43690counter2072positivephysicalcells/cnfregen/fullSATwitnessPASS. OriginalPythonRUP6checked3UNKNOWN300sec, noformalexclusionhere. Wrapperexit1aftercompletereceipts noted; artifacts independentlyvalidated.',
              'Verify savedproofs independently within frozen budgets; do not rerun native searches or relabel Python verifier timeout as certificate.'),
             ('N728','triple_action_rup','Certified common-board nine-card moving-triple obstruction',
              'ALL9SAME N727CNF/DRUP cases663932lines checked by independent arrayRUPNumba within500k/300sec each, noSATbackend; total65.698s.256brutesemantic+27525naiveUPqueries agree, oldPython6fullproofsagree, N727independentCNF/320tiny/43690counter/2072physicalpositive auditsPASS. Separate clean sequential all9certificate replay alsoPASS. CERTIFIED conditional sharedinitialtile/blankboard S9on84triples incompatiblewith4named equalinputwords/rawfirstordinary. NoinitialheadORDER/alphabetcap/80move/prefixpremises needed; notgeneralGAK/XGAK or solution.',
              'Different tile/reset/header/carrier premise or repaired wordpolicy; localize contradiction by subset witnesses/certificates before any fullphysical search. Same rejected projection cannot be rescued by more physical constraints.')]
    ledger=ROOT/'ledger.csv'; old=list(csv.DictReader(io.StringIO(ledger.read_text(encoding='utf-8-sig')))); known={r['id'] for r in old}
    for ident,folder,title,scope,revisit in entries:
        if ident in known: continue
        base=ROOT/'experiments'/folder
        stream=io.StringIO(newline=''); csv.writer(stream,quoting=csv.QUOTE_ALL,lineterminator='\r\n').writerow([ident,title,'OBSERVED',scope+' ResultSHA256='+sha(base/'result.json'),f'experiments/{folder}/RESULTS.md',revisit])
        with ledger.open('a',encoding='utf-8',newline='') as f:f.write(stream.getvalue())
        print(ident,sha(base/'result.json'))
    manifest=ROOT/'SHA256SUMS.txt'; content=manifest.read_text(); content,count=re.subn(r'(?m)^[a-f0-9]{64}(?=  ledger\.csv$)',sha(ledger),content);assert count==1
    manifest.write_text(content,encoding='utf-8',newline='\n')


if __name__=='__main__':main()
