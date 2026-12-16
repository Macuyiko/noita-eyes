"""Register logical reduction plus failed runtime prerequisite; no data decision."""
import csv,hashlib,io,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1]
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    a=json.loads((P/'audit.json').read_text());assert a['status']=='PASS_LOGICAL_ENCODING_AUDIT_ONLY' and a['source_decision_gate']=='NOT_RUN' and a['actual_fits']==a['source_native_fits']==a['controls_fits']==0
    for n,h in a['hashes'].items():assert sha(P/n)==h
    dep=json.loads((P/'fixed_dependency.json').read_text(encoding='utf-8-sig'));assert dep['version']=='1.9.dev19';known=json.loads((P/'known_inputs.json').read_text());bits=math.lgamma(83)/math.log(2)+math.log2(sum(math.comb(83,k) for k in range(38)))
    text='''# N179: compact header-rank-phase encoding verified; native decision gate unrun

The new model is not excluded or established. Source/actual/control decision
fits are ALLUNRUN because native runtime validation failed. A separate pure
Python audit verifies the logical encoding, tiny oracles and supplied known-key
assignments. It does not turn failed executable preflights into clean passes.
No q, support, plaintext or historical mechanism is recovered for the Eyes.

Model: first raw symbol h sets phase q(h), with unknown shared permutation q.
Body code p at body index t is q(c)-q(h)-t mod83; all codes must lie in one
unknown S of size<=37. Zero allowed. Gauge q(0)=0; no language, crib or plaintext
identity supplied. This q(header) phase is outside N168's numeric-header-affine
scope and inside the wider free-panel-phase family. Earlier exclusions and
failed blind-recovery tests remain unchanged.

SEMANTICS.md proves a factorization: one-hot Q assigns raw labels to ranks;
support indicators U are shared; per-panel B shifts U by the selected header
rank. Occurrence clauses then use Q=>B without enumerating every rank pair at
every occurrence. At the frozen prefix shape,24365 Boolean variables/227273
clauses replace4677631 direct occurrence rank-pair clauses. These are encoding
counts, not an actual solved-CNF claim. The actual CNF was not generated.
'''
    text+=f'\nA normalized q/support specification has at most {bits:.6f} bits of combinatorial parameters (82! choices times the number of subsets of83 of size<=37). Complete algorithm/header/clock/selection specification costs are additional; a character translation is not provided. No shorter-fit or historical-identification claim follows.\n'
    text+='''
Known-key checks:2 newly generated arbitrary circular-deck sources(K26/37),
seeds179001/179002, plus equivalent global relabelings179101/179102. All2054
original body cells physically replay; related views are not independent samples.
Each supplied source key [q,S] has a recorded exact hash. Truth is explicitly
supplied to construct auxiliary assignments; this is NOT native decision
calibration or recovered keys. Four known-prefix CNFs each satisfy every clause
under supplied key/auxiliary values:909092 literal-clause checks total.
The planned four source decision fits and four target/control fits remain unrun.

Independent pure-Python checker imports no encoding/native solver/worker. It
reconstructs every known CNF byte from the mathematical schema, validates source
RNG/keys/conjugate gauges and circular replay, and checks96 tiny cases against
exhaustive anchored rank permutations/support unions. It verifies all18784 tiny
schema clauses' hashes, and independently exhausts auxiliary assignments for124
small counter input vectors/3574 trials. Three damaged key/assignment/CNF-hash
artifacts fail. This does not establish native search capability at83 symbols.

The original native preflight internally tested764 counter assignments,96tiny
cases and44 RUP proofs, printed a PASS artifact, then its invocation exited1.
Tiny44 proof traces were NOTretained and are NOTreplayed by the independent audit;
their UNSAT classifications are checked instead by exhaustive finite oracles.
The original protocol bytes are restored by exact pre-recorded SHA256, with only
the later labelled runtime additions removed; original preflight/program/worker
remain preserved. No original failure is rewritten into a successful invocation.

Runtime investigation: an independent parent supervisor records native child
returncode3221226505(hexC0000409) even after a trivial SAT result and END print.
No precise native fault cause is established from this numeric code. Some
ordinary-call/nonunit-UNSAT controls exit0. A separately preserved plain-call
preflight also prints its test artifact then exits1. Switching to a persistent
venv resolves disappearing ephemeral launcher paths but not the native failure.
The intermediate proposed ordinary-call fix was insufficient; PREFLIGHT_STOP.md
supersedes that proposal. Never force exit0 or admit a nonzero decision here.

A single preflight-only check of documented python-sat1.9.dev19 reproduces the
root-unit/limited SAT failures; its nonunit UNSAT proof control exits0. This
version was not adopted for a source/actual fit. Original1.9.dev17 Glucose3
binary SHA256 a71abb7099171f9a77d70e4e66b495719cb6ef33b23b9b740e4cf648c8063249.
'''
    text+='The separately probed1.9.dev19 binary SHA256 is '+dep['native_sha256']+'.\n'
    text+='''
Three direct ephemeral-path probes failed before Python and are not native
test executions. All runtime errors remain separate from the encoding and
the ciphertext hypothesis. No source false-UNSAT, target compatibility witness,
target exclusion, actual DRUP proof, suffix prediction or language fit exists.
The standalone RUP proof-verifier path is implemented but unvalidated at the
actual problem scale. No solve-budget extension, old-key/oracle hint, changed
support cap, performance retuning after data evaluation or suffix rescue.

Sole data/corpus.json retains all1036 actual cells. Only its lengths/hash are
used to prepare supplied source fixtures. Planned actual fit would use original
full[1:floor(2*n/3))679 and unused348suffix, body b=fullpos-1; no boundary reset.
Coordinates zero-based/header-inclusive/half-open. All actual data were already
exposed. No actualcipher fits, language/meaning/source claim or solution.
Official PySAT documentation was consulted only for runtime API, and published
packages installed as tooling; no third-party cipher repository was executed,
no game execution or external contact. This backend issue does not by itself
block the overall puzzle goal or exclude a model. It prevents this particular
planned decision search from supporting a result.

| Artifact | SHA256 |
|---|---|
'''
    for n in list(a['hashes'])+['audit.json','fixed_dependency.json']:text+=f'| {n} | {sha(P/n)} |\n'
    text+='| data/corpus.json | '+sha(ROOT/'data/corpus.json')+' |\n';(P/'RESULTS.md').write_text(text,encoding='utf8')
    ledger=ROOT/'ledger.csv';manifest=ROOT/'SHA256SUMS.txt';before=ledger.read_bytes();pins=manifest.read_bytes();assert list(csv.DictReader(io.StringIO(before.decode())))[-1]['id']=='N178'
    scope='NewMODELONLY p=q(c)-q(header)-t mod83/sharedbijectionq0gauge/support<=37/noletters; NOTN168numericheader. FactoredQ/U/shiftedB CNF24365vars227273clauses vs4677631directoccurrencerankpairs; equivalenceproved. Pureindependentschemaaudit96tiny/44UNSAToracle/18784tinyclauses/124counterinputs3574aux/2SUPPLIEDkeyfixtures2054bodycells+equivglobalviews/909092knownclausechecks3damagesPASS. NOTblinddecision-keyrecovery. Original764counter96tiny44internalRUPpreflight PRINTSPASSbutEXIT1; traces44NOTretained-audited. OriginalprotocolEXACThashrestored/code-worker-failurespreserved. Supervisor nativechild3221226505(C0000409)afterSAT/END; plain-callvariantALSOexitfailure;1.9.dev17andone1.9.dev19preflightprobe failure/noadoptednewbackend;causeUNKNOWN/somecontrols0. Threeexpiredlauncher probesBEFOREPython/notnative. ALL4sourcecal+4actual-controlfitsUNRUN/runtimegateNOT_RUN;zeroactualCNF/SAT-UNSATclaim/suffixprediction/key-language-meaning-solution. Full1036lengths/hashonly/planned679prefix348suffix/b=fullpos-1/allpreviouslyexposed. AuditSHA256'+sha(P/'audit.json')+'.'
    row=['N179','Factored header-rank progressive support encoding and failed native runtime prerequisite','OBSERVED',scope,'experiments/header_rank_phase/RESULTS.md','A separately validated working runtime with fresh prefrozen decision calibration, or different justified inference; not printed PASS/native Boolean after process failure as success, supplied key as recovered, or unrun target as exclusion.']
    buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\r\n').writerow(row);after=before+buf.getvalue().encode();old=hashlib.sha256(before).hexdigest().encode();new=hashlib.sha256(after).hexdigest().encode();updated=[];count=0
    for line in pins.splitlines(keepends=True):
        if line.rstrip().endswith(b'  ledger.csv'):assert line.startswith(old+b'  ');line=new+line[64:];count+=1
        updated.append(line)
    assert count==1 and ledger.read_bytes()==before and manifest.read_bytes()==pins
    ledger.write_bytes(after);manifest.write_bytes(b''.join(updated));print('Registered N179: logical encoding verified, native decision gate unrun; no cipher conclusion.')
if __name__=='__main__':main()
