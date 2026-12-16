# N123: complete numeric linear ciphertext-feedback family

Frozen before generation, recovery, or target fitting. Read baseline and ledger
N06/N07/N25/N33/N116. Those results remain unchanged. No construction evidence
establishes this family; this is a bounded algebraic completeness test of a
surviving numeric hypothesis, not a coefficient selected to rescue old text.

MODEL: code_i=(C_i-a*C_(i-1)) mod83; previous ciphertext is zero at every panel
start; ALL first symbols included. One arbitrary F:0..82 -> character shared
across all panels. Search every a=0..82. A nonzero coefficient on C_i and an
additive constant are absorbed into F, so this exhausts two-input linear forms
with nonzero current coefficient in the documented numeric ordering. It does
not exhaust arbitrary label orderings, clocks, nonlinear forms or IV policies.
The a=0,1,82 subfamilies overlap N06/N07/N25. No per-panel keys, skips or cribs.

DATA: sole actual data/corpus.json, all1036 cells, SHA256
6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276.
Train full[0:floor(2*n/3)) per panel (688), freeze the joint coefficient/map
winner before evaluating 348 suffix cells. Retain the preceding raw value
across the split; no ngram spans split/panel boundaries. All actual data and
resource families previously exposed; retrospective evaluation only.
Coordinates zero-based, header-inclusive, half-open.

OBJECTIVE: unchanged N06 English/Finnish spaces/letters four modes, pinned
Holmes/Aho resources and cached N111 model NPZs. Same quadgram plus monogram-KL
score. Exactly eight independent restarts per EACH of83 coefficients, each
250000 proposals, resource-unigram initial maps, 80% reassign/20% swap, uniform
proposed letters. Four xorshift32 draws per proposal including no-ops, temperature
15 -> .5 exponential. Select highest fresh CPU-rescored training score, ties
coefficient then restart. No screening, warm starts, suffix selection or reruns.
166000000 proposals per complete fit. GPU83-label adaptation of the small N113
kernel/host is byte-reproducibly recorded; no old workspace dependencies.

RECOVERY: before any fits, check all input lengths, source roundtrips and GPU
83-label mechanics against full-rescoring CPU proposal traces on random data.
Generate two new key/carrier seeds per mode, a drawn uniformly from2..81 via
domain-separated seed. Sources are full1036-character passages starting at
1/3 and2/3 of available start positions in each normalized resource's final20%.
These sources/prose family are previously exposed, keys/carriers are fresh.
Allocate83 codes minimum2 per occurring char, remaining greedily by
frequency/(count+1); shuffle labels. Generate C_i=code_i+a*previous mod83;
avoid code_i=(1-a)*previous after first cell, which would repeat raw ciphertext.
No retries or conditioning on complete raw-label coverage. Worker receives
prefix raw only, never true coefficient/map/plaintext or suffix. Both first
English-space plants must recover >=90% train AND suffix chars and beat best
constant suffix score. Otherwise all remaining plants/target/controls UNRUN.
If pass, admit each other mode only if both of its plants meet the same gate.
Report true coefficient agreement but plaintext recovery is admission criterion.

CONTROLS: for each admitted mode fit actual and same16 N98 global bijections,
preserving headers/66/5 and ALL raw equalities, repeats, motifs and overlaps.
Same full83*8*250k fitting/selection budget for each. The a=0 subfamily is exactly
invariant; general numeric family need not be. Report any measured equivalence
without treating it as independent replication. Report all mode suffix ranks,
all full texts, and max-over-admitted-mode margin above constant baselines.
No overlap counts as independent evidence or selected rank as global p-value.

FALSIFIER: failure on plants invalidates solver admission, not model/language.
On actual data, incoherent full texts or poor frozen suffix behavior mean no
plaintext lead, never an exhaustive family exclusion. Only coherent whole-text
meaning plus predictive evidence can support a solution. A score alone cannot.

BUDGET: one GPU worker at a time. <=1000 proposals per launch. Worker600s checked
between chunks, parent720s process-tree kill/reap; timeout UNKNOWN, no retry.
At most76 fits. Preserve outputs, counters, raw source/code/model/input/key
hashes. Independently audit all saved profiles/fresh scores/selection, literal
codecs, controls, full evaluation, and damaged-artifact rejection. Audit is not
a global optimizer proof or replay of every full rejected proposal. Run baseline
verify and append concise ledger afterward. Cipher remains unsolved unless the
full solve requirements are actually demonstrated.
